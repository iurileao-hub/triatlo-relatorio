# Emenda E2 — juízes e execução da avaliação

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e falas literais e motivos pessoais viraram descrição neutra.

**Fechada em 01/12/2026, 11h10, antes de qualquer peça ser vista por juiz ou pelo autor.** Onde diverge de
`mecanica.md` ou da Emenda E1, vale esta emenda.

## 1. Painel de juízes (decisão do autor, 01/12 10h52)

| família | juiz | harness | modo |
|---|---|---|---|
| Anthropic | **`claude-fable-5-2`** (no lugar do `claude-opus-5-5`), esforço high | Claude Code | só leitura (`--tools Read,Grep,Glob`) |
| OpenAI | `gpt-6.2-astra`, esforço high | Codex | ver §2 |
| Google | `gemini-4-carbon-high` | agy | sandbox com o pacote montado só leitura |

- A família do juiz Anthropic não muda: a mecânica ENEM (§2 da mecânica) segue igual.
- **Limitação declarada:** o Fable é também o braço A. Sua nota às peças da família Anthropic já fica fora do placar
  (ENEM); na medida de autopreferência (mecânica §5), o Δ do juiz Anthropic passa a misturar preferência pela própria
  família com preferência pelo próprio modelo. Reportado assim, separando as peças de A das de B.
- **O Carbon-juiz só roda depois do fim das tarefas do agy** (mesma cota do Carbon-competidor). O executor recusa
  rodá-lo com processo competidor vivo.

## 2. Equivalência do modo só leitura do Codex

A mecânica pedia `codex -s read-only`. A sonda de 01/12 11h mostrou que o sandbox interno do Codex abre um `bwrap`
dentro do nosso e o kernel recusa ("No permissions to create a new namespace"): o juiz não conseguia nem ler um
arquivo. O Astra-juiz roda com o sandbox interno desligado e a garantia de só leitura vem do `bwrap` externo (o
pacote é montado `--ro-bind`; a sonda prova que `touch` falha com "Read-only file system"). É o mesmo arranjo dos
competidores. Como o Astra e o Carbon têm terminal, cada chamada passa pela mesma varredura de comandos suspeitos
(rede, instalação) da auditoria dos competidores; ocorrência fica gravada no resultado e no log.

## 3. Execução (`juizes/julgar.py`)

- **Em série por juiz** (um processo por juiz, com trava contra duplicata); juízes diferentes podem rodar ao mesmo
  tempo (cotas diferentes).
- **Limite de uso ou falha de infraestrutura:** espera 10 min e recomeça a chamada **do zero, em sessão nova**, por
  até 10 h. Diferente da D6 dos competidores (que continua a sessão): uma nota de juiz só vale vinda de uma sessão
  completa e válida, e recomeçar não prejudica nenhum braço. Três falhas seguidas que não pareçam de cota encerram a
  chamada como falha do juiz, para inspeção.
- **JSON inválido:** uma correção na mesma sessão com a mensagem de erro; falhou de novo → sessão nova (mecânica §1);
  no máximo três sessões.
- **Retomável:** chamada com resultado gravado é pulada ao relançar.
- **Ordem:** por peça, nota → (T3) medida contemplativa → palpite de família, as duas últimas em sessões novas e só
  com a nota gravada (E1 §1.5). Ordem das peças sorteada por juiz e prova (semente 20261201), gravada em
  `ordem-<juiz>.json`.
- **Meios iguais (E1 §3.5):** o Fable e o Carbon leem os recortes da pasta; o Astra os recebe anexados (`-i`). Os
  três recebem os mesmos arquivos.

## 4. Calibração (E1 §5.1)

Feita nas seis peças do piloto (três da T2 e três da T3; 15 chamadas por juiz), primeiro com Fable e Astra
(autorização do autor, 01/12 10h52) e com o Carbon depois do
fim das tarefas do agy. A calibração da T1 fica para quando o executor da T1 (fusão em clusters, verificação em dois
tempos) estiver pronto.
