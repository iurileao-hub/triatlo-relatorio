# Emenda E6 — T2 e T3: Opus e Sol como juízes secundários (concordância e autopreferência)

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e falas literais e motivos pessoais viraram descrição neutra.

**Aberta e fechada em 04/12/2026, 19h35 (decisões do autor), antes da primeira chamada de juiz.** Não muda a E3 no que
ela define como nota: onde a E3 diz "nenhuma chamada de juiz-modelo nessas provas", vale esta emenda; todo o resto
da E3 continua valendo.

## 0. Por quê e o que já se sabia (declaração de tempo)

- Motivo declarado pelo autor, depois de julgar a T2: saber **o quanto os modelos concordam com ele e o quanto
  favorecem a própria família**. Estendido à T3 na mesma decisão.
- **Esta emenda é posterior ao julgamento da T2 pelo autor** (notas dadas, ainda sem trava). O autor viu as seis peças
  da T2, sem saber a autoria. **É anterior à chave e a qualquer trava do autor na T2 e na T3.**
- Por isso os juízes **não entram na nota**: a decisão de trazê-los nasceu de ter visto as peças, e uma regra de
  pontuação mudada depois de ver o material não pode decidir o vencedor.

## 1. O que NÃO muda

- **Q da T2 e da T3 = nota do autor** (E3 §1). Vencedor, empate técnico (< 5 pontos) e regra de decisão (§9 do
  protocolo, 30 dias de teste) dependem só dela. Nenhuma discordância dos juízes vira empate (não há análogo do D11).
- Rubricas, prompts dos juízes (`prompt-t2.md`, `prompt-t3.md`, `prompt-t3-contemplativa.md`,
  `prompt-cegamento.md`, versão E1) e pacotes do painel (lista branca da E1 §1): sem mudança de texto.

## 2. Juízes e execução

- **Opus (`claude-opus-5-5`, esforço high, Claude Code, só Read/Grep/Glob)** e **Sol (`gpt-6.2-sol`, esforço high,
  Codex, terminal dentro do bwrap, sem web)**. São os braços B e D: nenhum é neutro, e é isso que se quer medir.
- Cada juiz julga **as seis v2 do escopo** de cada prova: os mesmos códigos cegos do pacote do autor
  (`iuri/NN-<cód>`),
  selecionados pelo nome da pasta, sem abrir a chave. v1 e réplicas extras ficam fora (E3 §1).
- Por peça, em sessões novas e isoladas: `nota` → (T3) `contemplativa` → `cegamento` (E1 §1.5). Ordem sorteada por
  juiz e prova (semente 20261201). T3: referências em amostra de até 12 (E1 §4.2), sem web.
- Retomada após limite de uso e JSON inválido: como na E2 §3 (`juizes/julgar.py`).
- **Rodam antes da trava do autor** (por decisão do autor, para aproveitar as janelas de uso). A independência é
  garantida pelo
  procedimento: as notas do autor nunca vão a juiz; as saídas dos juízes (`/srv/triatlo/julgamentos/placar/t2|t3/`)
  não são lidas pelo coordenador nem mostradas ao autor antes da chave; o terminal só mostra contagens de conclusão.
- **Neon (`gemini-4-neon-high`, agy):** julga T2 e T3 do mesmo modo **só depois** da T1 (E5), se sobrar cota; nunca
  disputa cota com a T1. Sem cota, fica ausente, declarado.

## 3. Medidas (secundárias, publicadas ao lado do placar)

Notas sempre **antes** das penalidades de script, para os três avaliadores (portões e referências são do script,
não de juízo).

1. **Concordância com o autor**, por juiz e prova: τ de Kendall entre a ordem por nota do juiz e a ordem do autor
   (notas,
   ranking do autor no desempate); diferença média de nota juiz − autor (severidade); concordância por critério
   (níveis).
2. **Concordância Opus × Sol**, pelas mesmas medidas.
3. **Autopreferência**: para cada peça, nota do juiz menos a do outro juiz; média desse Δ nas peças da família do
   juiz contra a média nas peças das outras famílias (diferença das diferenças). Referência externa: a nota do autor
   na
   mesma peça (Δ juiz − autor, família própria × outras). Com 2 peças por família, **descritivo**, sem teste de
   significância e sem conclusão causal.
4. **Cegamento**: palpite de família de cada juiz por peça, com confiança, ao lado do palpite do autor.
5. T3: contemplativa dos juízes ao lado da do autor (concordância nas três categorias).

## 4. Trava

Com a fila de um juiz completa, **antes** de qualquer leitura e da chave:
`python3 juizes/julgar.py travar --conjunto=placar --tarefas=t2,t3 --juiz=<juiz>` →
`analise/travas/t23-<juiz>.sha256` → commit. A desblindagem confere essas travas antes de calcular as medidas do §3.
O script das medidas é escrito e testado com notas fictícias antes da chave.
