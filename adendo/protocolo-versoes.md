# Adendo de versões AV1: GPT-6.2 Astra × GPT-6.3 Astra (pré-registro)

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e motivos pessoais viraram descrição neutra. Uma nota da edição,
> marcada como tal, corrige uma premissa do §1.

**Fechado em 11/12/2026, antes da primeira execução.** Decisões do autor às 18h50–19h15 (na sessão principal do
coordenador; a dedicada não estava aberta). Fora do ranking do Triatlo: não muda vencedor, placar, regra de decisão
(§9, 30 dias) nem a desblindagem. Material selado intocado (`runner/manifesto.py conferir` passa).

## 0. Por que existe

O GPT-6.3 Astra saiu em 11/12, 24 dias depois do 6.2 (braço C do Triatlo), com o Triatlo ainda sem chave aberta.
Em vez de trocar o braço (quebraria o pré-registro e o cego do autor), um adendo separado mede a pergunta que o
lançamento tornou interessante:

> **Quanto muda um modelo entre duas versões seguidas, comparado ao que separa as famílias no Triatlo?**

## 1. Desenho: controle concorrente

- **Braços:** G = `gpt-6.2-astra`, H = `gpt-6.3-astra`. Ambos pelo Codex CLI **0.177.1** (a mesma para os dois;
  os competidores do Triatlo rodaram na 0.172.0), esforço high, mesmo adaptador do runner selado.
- **Provas:** só T2 (infográfico) e T3 (aula). **T1 fora** (autor, 18h50): 6 fósseis e 1 execução por repo dão
  ruído de ±17 pontos de recall por fóssil, e o pool exige juízes-modelo.
  *[Nota da edição pública: o Triatlo teve 5 fósseis, não 6; o repositório menor não tinha conserto elegível;
  com 5, cada fóssil vale 20 pontos de recall.]*
- **Réplicas: 2 + 2 por prova, NOVAS e concorrentes** (autor, 19h15). As réplicas inéditas do 6.2 que o primeiro
  desenho supunha não existem: a D5 (01/12) cortou T2/T3 para 1 réplica, e a do Astra (`t2-C-r3`, `t3-C-r3`) é a que
  o autor julga no Triatlo. Réplicas novas das duas versões, no mesmo período, isolam a versão de CLI, data e
  servidor.
- **Ordem:** pares (prova × réplica) sorteados com semente 20261211; dentro dos pares, contrabalanço ABBA
  (H G | G H | H G | G H). Execução em série (como a raia Codex do Triatlo).
- **Igual ao Triatlo em tudo o mais:** prompts de `tarefas/`, sandbox, render da T2, autorrevisão em sessão única,
  tetos (60 min criação, 20 min revisão), pausa por cota com continuação (D6), regras D2–D4, auditoria de busca na
  web / gerador de imagem (`analise/auditoria.py`), limpeza de identidade no pacote. Modo persistente do 6.3 **não**
  usado (o 6.2 não tem; os tetos são os mesmos).
- **Execução:** `adendo/versoes.py` (importa `runner/retomar.py` e `runner/run.py`; troca só pasta, log e itens).
  Saídas em `/srv/triatlo/adendo-versoes/runs/av1-<prova>-<G|H>-r<n>`.

## 2. Julgamento

- **O autor, cego à versão**, só a v2, com as rubricas da E3 (0–4 por critério → 0–100), num pacote próprio com
  códigos aleatórios (8 peças: 4 pôsteres, 4 aulas). **Depois** de travar T2/T3 do Triatlo, nunca misturado ao
  pacote do Triatlo. Depois das notas: **preferência forçada** em cada par sorteado 6.2 × 6.3 (2 por prova) e
  **palpite de versão** por peça (teste de cegamento).
- Referências da T3: conferidas como no Triatlo (verificadores em sessão nova, o autor decide "inventada").
- **Juiz secundário:** Opus 5.5 (outra família), mesmas rubricas e prompts de juiz da E6, cada peça isolada.
  Sol fora (mesma família do Astra). Medida de concordância, não entra no Δ principal.
- Palpites selados antes de o autor ver qualquer peça: coordenador (`adendo/palpites/coordenador.md`, neste commit) e
  autor.

## 3. Análise (travada aqui)

- **Δ por prova** = média(H) − média(G) da nota do autor.
- **Amplitude intra-versão** = média, entre G e H, da diferença absoluta entre as duas réplicas da mesma versão.
- **"A versão importa" numa prova** só se |Δ| ≥ 5 (régua de empate técnico do Triatlo) **E** |Δ| > amplitude
  intra-versão. Caso contrário: "não distinguível com n = 2", declarado.
- **Contexto:** Δ ao lado da distância entre famílias no placar do Triatlo (1º × 6º e vizinhos) na mesma prova.
- **Âncora:** nota do autor na `t?-C-r3` (Triatlo, CLI 0.172) × média de G: deriva de réplica + CLI + data, reportada.
- Preferências pareadas, palpite de versão, Opus × autor, tempo, custo-API-equivalente (`precos.toml`; preço do 6.3
  igual ao do 6.2 segundo a OpenAI) e % de cota consumida: descritivos.
- n = 2 por versão e prova: **resultado descritivo**, nenhum teste de significância; o post diz isso.

## 4. Pares futuros (protocolo genérico, autor, 18h50)

O mesmo protocolo vale para outro par de versões consecutivas lançado antes do post, por decisão do autor no
momento: em particular **Opus 5.5 × Opus 5.6** (se sair), Claude Code, mesmas regras, ids `av2-…`. Com dois pares,
o post compara o salto de versão em duas famílias.

*Acréscimo 11/12 19h25 (autor; não altera o AV1):* para o av2, o Opus 5.5 roda **junto** com o 5.6 (2+2 novas,
ABBA), não antes. Inventário do 5.5 hoje: extras válidas e nunca vistas `t2-B-r3` (30/11, CLI 2.1.332), `t3-B-r2`
(01/12, 2.1.333) e `t3-B-r3` (30/11, 2.1.332); no av2 servem de âncora, como a r3 do Astra no AV1.

## 5. Falhas e desvios

- Falha de infraestrutura e cota: regras D2–D6 do Triatlo, sem mudança. Espera máxima por cota: 10 h por item.
- Desvio deste adendo → seção "Desvios do AV1" abaixo, datada, antes de qualquer peça vista.

## Desvios do AV1

### D-AV1-1 (14/12/2026, 09h55): a T3 longa sai do julgamento do autor; entra a T3r, "Parecer"

- **Viola a letra do §5** ("antes de qualquer peça vista"): o autor decidiu a troca **depois de ver as 4 aulas**, cego
  à
  versão e antes da chave. Motivo declarado: custo e qualidade do julgamento (aula de 3–5 mil palavras lenta de
  julgar;
  qualidade baixa nas quatro), não resultado. **O construto muda**: de aula integradora longa para
  raciocínio verificável curto. Não é a mesma T3 e o post não a trata como tal.
- **As 4 aulas** (`av1-t3-*`) ficam congeladas. O julgamento do juiz Opus já travado (`analise/travas/av1-opus.sha256`)
  segue válido e entra no post como "T3 longa: executada, só juiz secundário, descritiva, fora da regra" (lembrando
  que a rubrica do juiz-modelo não discriminou na calibração do Triatlo). Notas parciais do autor na página do AV1, se
  houver, são travadas e não analisadas. Ninguém rejulga depois da chave.
- **T3r (desenho do Fable 5.2, revisado pelo coordenador; decisões do autor 14/12 ~09h50):** prompt único
  `adendo/t3r/prompt.md`; dois enunciados do mesmo molde, com dados FICTÍCIOS na pasta: **P-A** (clínico) e **P-B**
  (ensino). Entrega `out/parecer.md`, ≤ 200 palavras, 4 campos fixos (veredito em 4 opções, ≤ 3 motivos com número,
  recomendação, o dado que falta). Gabarito (pontos-chave, alarmes falsos, erro central) fixado antes de qualquer
  execução, **fora do repo** (`/srv/triatlo/adendo-versoes/t3r-rascunho/`, 0700); hashes em
  `analise/travas/av1-t3r-gabarito.sha256`. Números do gabarito recalculados por script que lê só os CSV.
- **Execução:** `adendo/parecer_av1.py`. G e H como no §1; 2 réplicas por versão e enunciado (8 execuções),
  pares sorteados com semente 20261214 e ABBA. Difere do Triatlo, declarado: **turno único, sem autorrevisão**
  (molde da triagem), teto 20 min, cota fechada → refaz do zero (sem continuação D6), espera máxima 10 h por item.
  Sem calibração prévia em outro modelo e sem régua de família (por decisão do autor, executado diretamente no Astra).
- **Julgamento do autor (~20 min):** (1) SEM gabarito: 4 pares 6.2 × 6.3 (2 por enunciado, lado e ordem
  sorteados): qual levaria à reunião (A, B ou indistinguível), por peça usaria / com retoque / não usaria, um chip do
  que decidiu; (2) COM gabarito: por peça, K1–K5, alarmes falsos (0, 1, 2+), erro central; (3) palpite de versão por
  par. O autor pode vetar item do gabarito antes da chave (sai para todas as peças do enunciado; relatado com e sem).
  Corte na 200ª palavra pela regra de contagem da E1. Juiz Opus: mesmos pares em duas ordens sem gabarito, depois o
  mesmo checklist por peça isolada; descritivo.
- **Análise da T3r (substitui o §3 para esta prova):** nota por peça **N = pontos-chave (0–5) − alarmes falsos
  (teto 2), piso 0; erro central zera N.** Δ por enunciado = média N(H) − média N(G); Δ da prova = média dos dois.
  Amplitude intra-versão = média das 4 diferenças absolutas entre réplicas. **"A versão importa no raciocínio"** só
  se |Δ| ≥ 1,0 E |Δ| > amplitude E o sinal for o mesmo nos dois enunciados; senão "não distinguível com 2 × 2".
  **Saturação:** se ≥ 6 das 8 peças tiverem N = 5, ou todas N ≤ 1, nenhuma conclusão, nem de igualdade. Caem,
  declarados: âncora `t3-C-r3` e contexto contra a distância entre famílias. Descritivos: preferência nos 4 pares,
  usaria/retoque/não, palpite de versão, Opus × autor, e em quantos pares a preferência SEM gabarito apontou a peça
  de N maior (o par holístico humano enxerga rigor?). Análises exploratórias (a)–(b) do diário de 12/12 11h05 e H3
  da tese: na T3 passam a usar a T3r, com a escala dela, declarado.
- **Palpites** selados antes da primeira execução: coordenador (`adendo/palpites/coordenador-t3r.md`); o do autor,
  antes de ele
  ver qualquer peça da T3r.

### D-AV1-2 (14/12/2026, 10h38): o checklist da T3r passa ao juiz Fable; o autor fica com os pares e o palpite

- Decisão do autor, depois de travar a 1ª passada (pares sem gabarito, 10h35) e antes do checklist. Motivo: tempo.
- **Nota N da T3r (Δ, amplitude, regra "a versão importa", saturação) = checklist do Fable 5.2**, cada peça isolada,
  com o gabarito; mesma chamada só leitura dos juízes da E6 (`adendo/julgar_t3r.py --juiz=fable`), travada por hash
  antes de qualquer leitura. O Opus segue secundário (já travado); concordância Fable × Opus por item, descritiva.
  Ressalva declarada: o gabarito foi redigido pelo Fable 5.2 (outra sessão), que agora o aplica.
- **Do autor ficam:** a 1ª passada (escolha no par, uso, o que decidiu), o palpite de versão por par e o veto a item
  do
  gabarito (opcional). A medida "a preferência SEM gabarito apontou a peça de N maior?" continua, agora contra o N do Fable.
- **Caem, declarados:** H3 da tese e as análises exploratórias (a) e (b) na T3r, que pediam a nota do autor; na T3r
  ficam só com o N do juiz-modelo, rotuladas assim.
- Página: fase 2 reduzida ao palpite (gabarito para consulta), republicada sem novo sorteio (mesma chave).

