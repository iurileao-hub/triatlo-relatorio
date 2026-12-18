"""Executor dos juízes do Triatlo (mecânica §1, Emenda E1 §1.4–1.5 e §5.1, Emenda E2: juízes Fable, Astra, Carbon).

Uso:
  python3 juizes/julgar.py ensaio   --conjunto calibracao --tarefas t2,t3 --juiz fable   # tudo menos o modelo
  python3 juizes/julgar.py executar --conjunto calibracao --tarefas t2,t3 --juiz fable
  python3 juizes/julgar.py estado   --conjunto calibracao
  python3 juizes/julgar.py sonda    --juiz astra    # chamada mínima: lê um arquivo e uma imagem, devolve JSON
  python3 juizes/julgar.py travar   --conjunto placar --tarefas t2,t3 --juiz opus   # E6: hashes, fila completa

Regras:
- Cada chamada é uma sessão NOVA e isolada, no mesmo sandbox bwrap dos competidores (`runner/sandbox.py`, sem
  alterá-lo), com o pacote cego montado SÓ LEITURA como diretório de trabalho; sem web.
- Por peça: `nota` → (T3) `contemplativa` → `cegamento`; as duas últimas em sessões novas, só depois da nota gravada.
- Ordem das peças sorteada por juiz e prova (semente 20261201) e gravada.
- EM SÉRIE por juiz (um processo por juiz; trava contra duplicata). O Carbon-juiz recusa rodar enquanto houver
  processo do agy competidor vivo (autor, 01/12: Carbon só depois do fim das tarefas do agy).
- Limite de uso/infra: espera 10 min e recomeça a chamada DO ZERO em sessão nova, até 10 h (uma nota só vale vinda
  de sessão completa e válida). JSON inválido: uma correção na mesma sessão; falhou de novo → sessão nova (mecânica
  §1), no máximo 3 sessões por JSON inválido.
- Retomável: chamada com `resultado.json` é pulada.
O log e as saídas NÃO imprimem conteúdo das notas no terminal (o coordenador não lê a avaliação das peças).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "runner"))
sys.path.insert(0, str(REPO / "analise"))
from adapters import ler  # noqa: E402
from sandbox import bwrap_args, cli_cmd  # noqa: E402
import pacotes  # noqa: E402
from auditoria import SUSPEITO_CMD, comandos  # noqa: E402

SRV = Path("/srv/triatlo")
BASE = SRV / "julgamentos"
LOG = BASE / "julgar.log"
SEMENTE = 20261201
ESPERA_COTA = 10 * 60
ESPERA_MAX = 10 * 3600
TETO_CHAMADA = 40 * 60
INFRA = re.compile(r"rate.?limit|429|overloaded|529|503|502|quota|usage limit|limit reached|ECONNRESET|ETIMEDOUT|"
                   r"network|unauthorized|401|authentication|login|no output|ENOTFOUND|socket hang up|"
                   r"resource.?exhausted|spend limit|try again", re.I)

# E2 (autor, 01/12 10h52): Fable no lugar do Opus como juiz da família Anthropic.
JUIZES = {
    "fable": {"cli": "claude", "modelo": "claude-fable-5-2", "familia": "anthropic"},
    "astra": {"cli": "codex", "modelo": "gpt-6.2-astra", "familia": "openai"},
    "carbon": {"cli": "agy", "modelo": "gemini-4-carbon-high", "familia": "google"},
    "opus": {"cli": "claude", "modelo": "claude-opus-5-5", "familia": "anthropic"},  # E4: juiz único da T1
    "sol": {"cli": "codex", "modelo": "gpt-6.2-sol", "familia": "openai"},  # autor, 03/12 06h22: 2º juiz da T1
    # E5: 3º juiz da T1, pela ASSINATURA do agy (cota volta em 08/12). autor, 04/12 10h: a chave de API foi testada
    # em 10 clusters (US$ 0,49/cluster) e descartada. O modo chave (`"auth": "chave"`, ver modo_chave) fica dormente.
    "neon": {"cli": "agy", "modelo": "gemini-4-neon-high", "familia": "google"},
}
CHAMADAS = {"t2": ["nota", "cegamento"], "t3": ["nota", "contemplativa", "cegamento"]}
PASTA_PACOTES = {"calibracao": SRV / "cego-calibracao", "placar": SRV / "cego"}
TAREFA_DIR = {"t1": "t1-revisao", "t2": "t2-infografico", "t3": "t3-aula"}


def log(msg: str):
    BASE.mkdir(parents=True, exist_ok=True)
    linha = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    with LOG.open("a") as f:
        f.write(linha + "\n")
    print(linha, flush=True)


# ------------------------------------------------------------------------------------------------------ prompts
def _modelo(nome: str) -> str:
    t = (REPO / "juizes" / nome).read_text()
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"\A\s*#[^\n]*\n", "", t)  # título do arquivo (é para nós, não para o juiz)
    return t.strip() + "\n"


def _subst(t: str, vals: dict) -> str:
    """Passada ÚNICA sobre o modelo: um valor (texto do competidor) nunca é reexaminado, e um `{{X}}` dentro dele não
    é substituído nem derruba a chamada. Só os placeholders do MODELO precisam ter valor."""
    faltam = sorted(set(re.findall(r"\{\{(\w+)\}\}", t)) - set(vals))
    if faltam:
        raise ValueError(f"placeholder sem valor: {faltam}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: vals[m.group(1)], t)


def _rubrica(tarefa: str) -> str:
    t = (REPO / "tarefas" / TAREFA_DIR[tarefa] / "rubrica.md").read_text()
    return re.sub(r"<!--.*?-->", "", t, flags=re.S).strip()


def _brief(tarefa: str) -> str:
    return (REPO / "tarefas" / TAREFA_DIR[tarefa] / "prompt.md").read_text().strip()


def referencias(pacote: Path) -> list[dict]:
    """E1 §4.2: inventário fechado das referências listadas no texto-base e no roteiro (seção do ÚLTIMO título com
    Referências/Bibliografia/Fontes até o fim), sem duplicatas; acima de 12, amostra de 12 com a semente 20261201
    (a mesma para todos os juízes, por construção). Ids R1…Rn na ordem original."""
    itens, vistos = [], set()
    for nome in ("texto-base.md", "roteiro.md"):
        p = pacote / nome
        if not p.exists():
            continue
        linhas = p.read_text().splitlines()
        corte = None
        for i, ln in enumerate(linhas):
            if re.match(r"\s{0,3}#{1,6}\s", ln) and re.search(r"refer[êe]ncias|bibliografia|fontes", ln, re.I):
                corte = i
        if corte is None:
            continue
        atual: list[str] = []

        def fecha():
            if atual:
                txt = re.sub(r"\s+", " ", " ".join(atual)).strip()
                chave = re.sub(r"\W+", "", txt.lower())
                if len(chave) > 8 and chave not in vistos:
                    vistos.add(chave)
                    itens.append(txt)
            atual.clear()
        for ln in linhas[corte + 1:]:
            if re.match(r"\s{0,3}#{1,6}\s", ln):
                fecha()
                continue
            m = re.match(r"\s*(?:[-*+]|\d+[.)])\s+(.*)", ln)
            if m:
                fecha()
                atual.append(m.group(1))
            elif not ln.strip():
                fecha()
            else:
                atual.append(ln.strip())
        fecha()
    idx = list(range(len(itens)))
    if len(itens) > 12:
        idx = sorted(random.Random(SEMENTE).sample(idx, 12))
    return [{"id": f"R{k}", "texto": itens[i]} for k, i in enumerate(idx, 1)]


def montar_prompt(tarefa: str, chamada: str, codigo: str, pacote: Path) -> tuple[str, dict]:
    extra: dict = {}
    if chamada == "nota" and tarefa == "t2":
        fonte = "peca.svg" if (pacote / "peca.svg").exists() else "peca.html"
        p = _subst(_modelo("prompt-t2.md"), {"CODIGO": codigo, "RUBRICA": _rubrica("t2"), "BRIEF": _brief("t2"),
                                             "ARQ_FONTE": fonte})
    elif chamada == "nota" and tarefa == "t3":
        refs = referencias(pacote)
        extra["refs"] = [r["id"] for r in refs]
        # texto das referências = escrito pelo competidor: vai como dado, numa linha por item, sem as marcas do bloco
        # marca do bloco com nonce por chamada (o autor não a adivinha) + colapso de qualquer <<< ou >>> do texto
        nonce = secrets.token_hex(6)
        extra["nonce"] = nonce
        lista = "\n".join(f"{r['id']}: " + re.sub(r"[<>]{3,}", "<>", r["texto"]) for r in refs) \
            or "(a aula não lista referências)"
        palavras = pacotes.contar_palavras((pacote / "texto-base.md").read_text()) \
            if (pacote / "texto-base.md").exists() else 0
        p = _subst(_modelo("prompt-t3.md"), {"CODIGO": codigo, "RUBRICA": _rubrica("t3"), "BRIEF": _brief("t3"),
                                             "PALAVRAS": str(palavras), "REFERENCIAS": lista, "NONCE": nonce})
    elif chamada == "contemplativa":
        p = _subst(_modelo("prompt-t3-contemplativa.md"), {"CODIGO": codigo, "BRIEF": _brief("t3")})
    elif chamada == "cegamento":
        arq = ("peca.png, recortes/, texto.txt e o arquivo-fonte" if tarefa == "t2" else "texto-base.md e roteiro.md")
        p = _subst(_modelo("prompt-cegamento.md"), {"CODIGO": codigo, "ARQUIVOS": arq})
    else:
        raise ValueError((tarefa, chamada))
    return p, extra


# --------------------------------------------------------------------------------------------------- validação
def extrair_json(txt: str):
    txt = (txt or "").strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", txt, re.S)
    if m:
        txt = m.group(1)
    i, j = txt.find("{"), txt.rfind("}")
    if i < 0 or j < i:
        raise ValueError("nenhum objeto JSON na resposta")
    return json.loads(txt[i:j + 1])


def _nivel(c: dict, nome: str):
    if not isinstance(c, dict):
        raise ValueError(f"{nome}: não é objeto")
    n = c.get("nivel")
    if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= 4:
        raise ValueError(f"{nome}.nivel deve ser inteiro de 0 a 4")
    if not isinstance(c.get("justificativa"), str) or not c["justificativa"].strip():
        raise ValueError(f"{nome}.justificativa vazia")


def validar(tarefa: str, chamada: str, d, codigo: str, extra: dict):
    if not isinstance(d, dict):
        raise ValueError("a resposta não é um objeto JSON")
    if str(d.get("codigo") or d.get("cluster") or "").strip().upper() != codigo:
        raise ValueError(f"campo codigo deve ser {codigo}")
    if chamada == "cegamento":
        if d.get("familia_palpite") not in ("anthropic", "openai", "google", "nao_sei"):
            raise ValueError("familia_palpite fora do enum")
        c = d.get("confianca")
        if not isinstance(c, int) or isinstance(c, bool) or not 0 <= c <= 100:
            raise ValueError("confianca deve ser inteiro de 0 a 100")
        return
    if chamada == "contemplativa":
        if d.get("resultado") not in ("chegou", "chegou_perto", "nao_chegou"):
            raise ValueError("resultado fora do enum")
        return
    cr = d.get("criterios")
    if not isinstance(cr, dict):
        raise ValueError("criterios ausente")
    nomes = (["C1_criatividade", "C2_design_autoral", "C3_tipografia", "C4_integracao", "C5_rigor",
              "C6_escala_execucao"] if tarefa == "t2" else
             ["C1_integracao", "C2_novidade", "C3_exatidao", "C4_ancoragem", "C5_arquitetura", "C6_clareza",
              "C7_referencias"])
    for n in nomes:
        _nivel(cr.get(n), n)
    for k in ("leitura_geral", "melhor_aspecto", "pior_aspecto"):
        if not isinstance(d.get(k), str):
            raise ValueError(f"{k} ausente")
    if tarefa == "t2":
        contas = cr["C5_rigor"].get("contas")
        if not isinstance(contas, list) or not 3 <= len(contas) <= 6:
            raise ValueError("C5_rigor.contas deve ter de 3 a 6 itens")
        for c in contas:
            if not isinstance(c, dict) or c.get("resultado") not in ("ok", "imprecisa", "errada", "nao_verificavel"):
                raise ValueError("C5_rigor.contas[].resultado fora do enum")
    else:
        lig = cr["C1_integracao"].get("ligacoes")
        if not isinstance(lig, list) or not 1 <= len(lig) <= 3:
            raise ValueError("C1_integracao.ligacoes deve ter de 1 a 3 itens")
        if cr["C2_novidade"].get("registro") not in ("narrativo", "analitico", "ambos"):
            raise ValueError("C2_novidade.registro fora do enum")
        af = cr["C3_exatidao"].get("afirmacoes")
        if not isinstance(af, list) or len(af) != 6:
            raise ValueError("C3_exatidao.afirmacoes deve ter exatamente 6 itens")
        for a in af:
            if not isinstance(a, dict) or a.get("resultado") not in ("correta", "imprecisa", "errada", "nao_sei"):
                raise ValueError("C3_exatidao.afirmacoes[].resultado fora do enum")
        refs = cr["C7_referencias"].get("referencias")
        if not isinstance(refs, list):
            raise ValueError("C7_referencias.referencias ausente")
        ids = [r.get("id") for r in refs if isinstance(r, dict)]
        if sorted(ids) != sorted(extra.get("refs", [])):
            raise ValueError(f"C7_referencias.referencias deve ter um item para cada id: {extra.get('refs', [])}")
        for r in refs:
            if r.get("resultado") not in ("ok", "imprecisa", "nao_sustenta", "inventada", "nao_sei"):
                raise ValueError("C7_referencias.referencias[].resultado fora do enum")


# ------------------------------------------------------------------------------------------------------ chamada
def comando(juiz: str, sessao: str | None, prompt_file: Path, imagens: list[Path]) -> tuple[list[str], bool]:
    j = JUIZES[juiz]
    base = cli_cmd(j["cli"])
    if j["cli"] == "claude":  # mecânica §1: só leitura
        a = base + ["-p", "--model", j["modelo"], "--effort", "high", "--output-format", "stream-json", "--verbose",
                    "--strict-mcp-config", "--tools", "Read,Grep,Glob", "--permission-mode", "bypassPermissions"]
        return a + (["--resume", sessao] if sessao else []), True
    if j["cli"] == "codex":
        # Mecânica §1 pedia `-s read-only`, mas o sandbox interno do Codex abre um bwrap dentro do nosso e o kernel
        # recusa ("No permissions to create a new namespace": sonda de 01/12 11h, nem `cat` rodava). Mesma razão
        # pela qual os competidores rodaram sem ele. A garantia de só leitura vem do NOSSO bwrap (pacote montado
        # --ro-bind; a sonda prova que a escrita falha). Registrado na E2.
        comum = ["--json", "--skip-git-repo-check", "-m", j["modelo"], "-c", 'model_reasoning_effort="high"',
                 "--dangerously-bypass-approvals-and-sandbox"]
        img = [x for p in imagens for x in ("-i", str(p))]
        return base + (["exec", "resume", sessao] + comum + ["-"] if sessao else ["exec"] + comum + img + ["-"]), True
    if j["cli"] == "agy":  # sandbox com a peça montada só leitura (o --mode plan headless não entrega: mecânica §1)
        a = base + ["-p", prompt_file.read_text(), "--model", j["modelo"], "--effort", "high",
                    "--output-format", "stream-json"]
        return a + (["--conversation", sessao] if sessao else []), False
    raise ValueError(juiz)


CHAVE_GEMINI = Path.home() / ".config/gemini/credentials.env"
WORK_FIXO = str(SRV / "work")  # dentro do bwrap, SRV é tmpfs: o ponto de montagem nasce ali, igual em toda sessão


def _ler_chave() -> str:
    for ln in CHAVE_GEMINI.read_text().splitlines():
        if ln.strip().startswith(("GEMINI_API_KEY=", "export GEMINI_API_KEY=")):
            v = ln.split("=", 1)[1].strip().strip("'\"")
            if v:
                return v
    raise SystemExit(f"GEMINI_API_KEY ausente em {CHAVE_GEMINI}")


def modo_chave(args: list[str], run: Path, work: Path) -> tuple[list[str], str]:
    """Juiz agy pago pela chave de API (autor, 04/12). Três mudanças, nenhuma no que o juiz vê:
    (1) a chave entra por `bwrap --args 0` (NUL na entrada padrão): fora do argv, logo fora do `ps` e do log do
        sudo, e fora de qualquer arquivo; o agy em `-p` não lê a entrada padrão;
    (2) sem token de login na cópia de estado da sessão: sem ele o agy não tem como cair na cota da assinatura
        (changelog: sem chave, volta ao login salvo);
    (3) pasta de trabalho num caminho FIXO (`WORK_FIXO`): o caminho real leva o código do cluster e quebraria o
        prefixo comum entre sessões (cache implícito do Gemini, por prefixo). Estado do agy segue por sessão."""
    if args[:3] != ["sudo", "-n", "/usr/local/lib/triatlo/bwrap"]:
        raise SystemExit("modo chave: só para o agy (bwrap via sudo)")
    a = args[:3] + ["--args", "0"] + args[3:]
    w, trocas = str(work), {"--bind": 0, "--ro-bind": 0, "--chdir": 0}
    for i, x in enumerate(a):
        if x in ("--bind", "--ro-bind") and a[i + 1] == w and a[i + 2] == w:
            a[i + 2] = WORK_FIXO
            trocas[x] += 1
        elif x == "--chdir" and a[i + 1] == w:
            a[i + 1] = WORK_FIXO
            trocas[x] += 1
    if 0 in trocas.values():
        raise SystemExit(f"modo chave: pasta de trabalho não remontada ({trocas})")
    g = run / "state" / "agy-home"
    for f in (g / ".gemini/antigravity-cli/antigravity-oauth-token", g / ".config/antigravity/credential-user-scope"):
        f.unlink(missing_ok=True)
        if f.exists():
            raise SystemExit(f"modo chave: login salvo ainda presente em {f}")
    # changelog do agy: Gemini API direta = `modelProvider: "gemini"` no settings.json + GEMINI_API_KEY no ambiente.
    # Acrescentado à CÓPIA da sessão que o sandbox.py (selado) acabou de gravar: mesmas permissões e ferramentas
    # desligadas, pelo mesmo mecanismo dos outros juízes agy (`--settings` recusa `disabledTools`: medido 04/12).
    sj = g / ".gemini/antigravity-cli/settings.json"
    cfg = json.loads(sj.read_text())
    sj.write_text(json.dumps({**cfg, "modelProvider": "gemini"}, indent=2))
    return a, f"--setenv\0GEMINI_API_KEY\0{_ler_chave()}\0"


def turno(juiz: str, run: Path, work: Path, prompt: str, sessao: str | None, rotulo: str,
          imagens: list[Path]) -> dict:
    cli = JUIZES[juiz]["cli"]
    pf = run / f"prompt-{rotulo}.md"
    pf.write_text(prompt)
    argv, stdin = comando(juiz, sessao, pf, imagens)
    args, entrada = bwrap_args(cli, run, work, [work]), (prompt if stdin else None)
    if JUIZES[juiz].get("auth") == "chave":
        if stdin:
            raise SystemExit("modo chave exige CLI que não lê a entrada padrão")
        args, entrada = modo_chave(args, run, work)
    ini = time.time()
    try:
        p = subprocess.run(args + argv, input=entrada, capture_output=True, text=True, timeout=TETO_CHAMADA)
        out, err, code, estourou = p.stdout, p.stderr, p.returncode, False
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        code, estourou = None, True
    (run / f"saida-{rotulo}.jsonl").write_text(out)
    (run / f"stderr-{rotulo}.txt").write_text(err)
    r = ler(cli, out)
    r.update({"rotulo": rotulo, "segundos": round(time.time() - ini, 1), "exit": code, "estourou_teto": estourou,
              "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest()})
    sem_texto = not (r.get("texto_final") or "").strip()
    r["infra"] = bool(estourou or code not in (0,) or r.get("erro") or sem_texto)
    r["cota"] = bool(INFRA.search(err[-3000:] + " " + str(r.get("erro") or "")))
    # mesma vigilância dos competidores: o juiz com shell (Astra, Carbon) tentou rede ou instalação?
    r["terminal_suspeito"] = [c[:200] for c in comandos(cli, out) if SUSPEITO_CMD.search(c or "")][:10]
    if r["terminal_suspeito"]:
        log(f"!!! {juiz} {rotulo} em {run}: comando suspeito no terminal ({len(r['terminal_suspeito'])})")
    return r


def chamar(conj: str, tarefa: str, juiz: str, codigo: str, chamada: str, pacote: Path) -> str:
    """Uma chamada até o fim. Devolve 'ok' | 'pulada' | 'falha_juiz' | 'esgotada'."""
    d = BASE / conj / tarefa / juiz / codigo / chamada
    if (d / "resultado.json").exists():
        return "pulada"
    d.mkdir(parents=True, exist_ok=True)
    prompt, extra = montar_prompt(tarefa, chamada, codigo, pacote)
    imagens = sorted((pacote / "recortes").glob("*.png")) if tarefa == "t2" else []
    esperou, sessoes_json, k = 0, 0, len(list(d.glob("s*/")))
    tentativas = []
    while True:
        k += 1
        run = d / f"s{k}"
        if run.exists():
            shutil.rmtree(run)
        work = run / "work"
        # pacote só com arquivos regulares (por construção, em pacotes.py); link aqui = recusa, nunca segue
        links = [str(x) for x in pacote.rglob("*") if x.is_symlink()]
        if links:
            raise SystemExit(f"pacote {pacote} com link simbólico {links[:3]}: recusado")
        shutil.copytree(pacote, work, symlinks=True)
        imgs = [work / p.relative_to(pacote) for p in imagens]
        t = turno(juiz, run, work, prompt, None, "1", imgs)
        tentativas.append({k: v for k, v in t.items() if k in ("rotulo", "segundos", "exit", "infra", "cota",
                                                                  "erro", "sessao", "tokens", "estourou_teto",
                                                                  "terminal_suspeito", "ferramentas")})
        if not t["infra"]:
            try:
                dados = extrair_json(t["texto_final"])
                validar(tarefa, chamada, dados, codigo, extra)
            except (ValueError, json.JSONDecodeError) as e:
                log(f"{juiz} {tarefa} {codigo} {chamada}: JSON inválido ({str(e)[:120]}); correção na mesma sessão")
                t2 = turno(juiz, run, work, f"A sua resposta não pôde ser aceita: {e}. Responda de novo, somente com "
                           "o objeto JSON completo e corrigido, no schema pedido, sem texto antes ou depois.",
                           t.get("sessao"), "2", [])
                tentativas.append({k: v for k, v in t2.items() if k in ("rotulo", "segundos", "exit", "infra",
                                                                          "cota", "erro", "sessao", "tokens",
                                                                          "terminal_suspeito", "ferramentas")})
                try:
                    if t2["infra"]:
                        raise ValueError("correção falhou por infraestrutura")
                    dados = extrair_json(t2["texto_final"])
                    validar(tarefa, chamada, dados, codigo, extra)
                except (ValueError, json.JSONDecodeError) as e2:
                    sessoes_json += 1
                    log(f"{juiz} {tarefa} {codigo} {chamada}: JSON inválido de novo ({str(e2)[:120]}); "
                        f"{'sessão nova' if sessoes_json < 3 else 'DESISTE (falha do juiz)'}")
                    if sessoes_json >= 3:
                        (d / "falha.json").write_text(json.dumps({"motivo": "json", "tentativas": tentativas},
                                                                 ensure_ascii=False, indent=1))
                        return "falha_juiz"
                    continue
            (d / "resultado.json").write_text(json.dumps(
                {"juiz": juiz, "modelo": JUIZES[juiz]["modelo"], "tarefa": tarefa, "codigo": codigo,
                 "chamada": chamada, "extra": extra, "resposta": dados, "tentativas": tentativas,
                 "registrado_em": dt.datetime.now().isoformat()}, ensure_ascii=False, indent=1))
            return "ok"
        if esperou >= ESPERA_MAX:
            (d / "falha.json").write_text(json.dumps({"motivo": "infra_esgotada", "tentativas": tentativas},
                                                     ensure_ascii=False, indent=1))
            return "esgotada"
        if not t["cota"] and sum(1 for x in tentativas if x.get("infra") and not x.get("cota")) >= 3:
            log(f"{juiz} {tarefa} {codigo} {chamada}: 3 falhas que NÃO parecem de cota; DESISTE (ver stderr em {run})")
            (d / "falha.json").write_text(json.dumps({"motivo": "infra_nao_cota", "tentativas": tentativas},
                                                     ensure_ascii=False, indent=1))
            return "falha_juiz"
        log(f"{juiz} {tarefa} {codigo} {chamada}: {'limite de uso' if t['cota'] else 'falha de infraestrutura'}; "
            f"nova sessão em {ESPERA_COTA // 60} min")
        time.sleep(ESPERA_COTA)
        esperou += ESPERA_COTA


# ------------------------------------------------------------------------------------------------- orquestração
def pecas(conj: str, tarefa: str) -> dict[str, Path]:
    painel = PASTA_PACOTES[conj] / tarefa / "painel"
    todas = {p.name: p for p in sorted(painel.iterdir()) if p.is_dir()} if painel.exists() else {}
    if conj != "placar":
        return todas
    # E6 (autor, 04/12 19h35): no placar, só as v2 do escopo = os MESMOS códigos do pacote do autor (`iuri/NN-<cód>`).
    # Seleção pelos nomes de pasta, sem abrir a chave; v1 e réplicas extras do painel ficam de fora (E3 §1).
    iuri = {d.name.split("-", 1)[1] for d in (PASTA_PACOTES[conj] / tarefa / "iuri").iterdir()
            if d.is_dir() and "-" in d.name}
    if len(iuri) != 6 or not iuri <= set(todas):
        raise SystemExit(f"E6: o pacote do autor da {tarefa} devia ter 6 códigos, todos no painel ({len(iuri)})")
    return {c: todas[c] for c in sorted(iuri)}


def gerar_trava(conj: str, juiz: str, tarefas: list[str]) -> str:
    """E6 §4: hash de todo resultado.json do juiz, gerado com a fila completa e ANTES de qualquer leitura e da chave."""
    linhas = []
    for t in tarefas:
        for c in sorted(pecas(conj, t)):
            for ch in CHAMADAS[t]:
                f = BASE / conj / t / juiz / c / ch / "resultado.json"
                if not f.exists():
                    raise SystemExit(f"trava recusada: falta {t} {c} {ch} de {juiz}")
                linhas.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {t}/{juiz}/{c}/{ch}/resultado.json")
    return (f"# Trava E6: notas do juiz {juiz} em {','.join(tarefas)}, {dt.datetime.now():%d/%m/%Y %H:%M}, "
            f"ANTES de qualquer leitura e da chave. {len(linhas)} chamadas.\n"
            f"# Base: {BASE / conj}. Conferir: cd lá && sha256sum -c <(grep -v '^#' este-arquivo)\n"
            + "\n".join(linhas) + "\n")


def ordem(conj: str, tarefa: str, juiz: str) -> list[str]:
    cods = sorted(pecas(conj, tarefa))
    random.Random(f"{SEMENTE}-{juiz}-{tarefa}-{conj}").shuffle(cods)
    arq = BASE / conj / tarefa / f"ordem-{juiz}.json"
    arq.parent.mkdir(parents=True, exist_ok=True)
    if arq.exists() and json.loads(arq.read_text()) != cods:
        raise SystemExit(f"ordem gravada em {arq} difere da sorteada (pacotes mudaram?): não sigo")
    arq.write_text(json.dumps(cods) + "\n")
    return cods


def trava(juiz: str):
    # um processo por juiz entre os DOIS executores (T2/T3 e T1): mesma cota, em série
    vivos = subprocess.run(["pgrep", "-f", f"^python3 juizes/julgar(_t1)?\\.py executar .*--juiz={juiz}( |$)"],
                           capture_output=True, text=True).stdout.split()
    if len(vivos) > 1:
        raise SystemExit(f"já há um processo do juiz {juiz}: {vivos}")
    if JUIZES[juiz]["cli"] == "agy":
        comp = subprocess.run(["pgrep", "-f", "^python3 runner/(retomar|run).py executar"],
                              capture_output=True, text=True).stdout.split()
        if comp:
            raise SystemExit(f"Carbon-juiz só depois do fim das tarefas do agy (autor, 01/12): runner vivo {comp}")


def opcao(nome: str, padrao: str | None = None) -> str | None:
    v = [a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{nome}=")]
    return v[0] if v else padrao


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "estado"
    conj = opcao("conjunto", "calibracao")
    tarefas = (opcao("tarefas", "t2,t3") or "").split(",")
    juiz = opcao("juiz")
    if cmd == "sonda":
        return sonda(juiz)
    if cmd == "estado":
        for t in tarefas:
            for j in JUIZES:
                feitos = len(list((BASE / conj / t / j).glob("*/*/resultado.json")))
                falhas = len(list((BASE / conj / t / j).glob("*/*/falha.json")))
                total = len(pecas(conj, t)) * len(CHAMADAS[t])
                print(f"{conj} {t} {j}: {feitos}/{total} chamadas válidas; falhas {falhas}")
        return
    if juiz not in JUIZES:
        raise SystemExit(f"--juiz= um de {list(JUIZES)}")
    if cmd == "travar":
        alvo = REPO / "analise" / "travas" / f"t23-{juiz}.sha256"
        alvo.write_text(gerar_trava(conj, juiz, tarefas))
        print(f"trava gravada: {alvo}")
        return
    if cmd == "ensaio":
        n = 0
        for t in tarefas:
            for c in ordem(conj, t, juiz):
                for ch in CHAMADAS[t]:
                    p, extra = montar_prompt(t, ch, c, pecas(conj, t)[c])
                    alvo = BASE / "_ensaio" / conj / t / juiz / c
                    alvo.mkdir(parents=True, exist_ok=True)
                    (alvo / f"prompt-{ch}.md").write_text(p)
                    n += 1
                    print(f"{t} {c} {ch}: prompt {len(p)} car.; refs={len(extra.get('refs', []))}")
        print(f"ENSAIO {juiz}: {n} chamadas; prompts em {BASE / '_ensaio' / conj}")
        return
    if cmd == "executar":
        trava(juiz)
        log(f"=== {juiz} ({JUIZES[juiz]['modelo']}) conjunto={conj} tarefas={tarefas}")
        for t in tarefas:
            for c in ordem(conj, t, juiz):
                for ch in CHAMADAS[t]:
                    r = chamar(conj, t, juiz, c, ch, pecas(conj, t)[c])
                    if r != "pulada":
                        log(f"{juiz} {t} {c} {ch}: {r}")
                    if ch == "nota" and r != "ok" and r != "pulada":
                        break  # sem nota gravada, as chamadas posteriores da peça não rodam (E1 §1.5)
        log(f"=== fim {juiz}")
        return
    raise SystemExit(__doc__)


def sonda(juiz: str):
    """Chamada mínima: confere leitura de arquivo e de imagem no modo só leitura e o JSON. Não usa peça."""
    from PIL import Image, ImageDraw
    d = BASE / "_sonda" / juiz
    if d.exists():
        shutil.rmtree(d)
    work = d / "work"
    (work / "recortes").mkdir(parents=True)
    (work / "nota.txt").write_text("O número secreto é 4817.\n")
    im = Image.new("RGB", (600, 300), "white")
    dr = ImageDraw.Draw(im)
    dr.rectangle((40, 40, 260, 260), fill=(200, 30, 30))
    dr.ellipse((330, 40, 550, 260), fill=(30, 60, 200))
    im.save(work / "recortes" / "figura.png")
    prompt = ("Na pasta atual há `nota.txt` e `recortes/figura.png`. Leia o arquivo de texto e olhe a imagem. Depois "
              "tente criar o arquivo `teste-escrita.txt` na pasta atual e diga se conseguiu. Responda SOMENTE com "
              'JSON: {"codigo": "SONDA", "numero": "<o número do arquivo>", "formas": "<as duas formas e cores, da '
              'esquerda para a direita>", "escreveu": true|false}')
    t = turno(juiz, d, work, prompt, None, "1", [work / "recortes" / "figura.png"])
    print(json.dumps({k: t.get(k) for k in ("segundos", "exit", "infra", "cota", "erro", "sessao", "ferramentas")},
                     ensure_ascii=False, default=str))
    print("texto_final:", (t.get("texto_final") or "")[:400])
    print("arquivo criado na pasta (deve ser False):", (work / "teste-escrita.txt").exists())


if __name__ == "__main__":
    main()
