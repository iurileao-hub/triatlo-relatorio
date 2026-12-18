# Emenda E4 — T1 julgada por um juiz Opus

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e falas literais e motivos pessoais viraram descrição neutra.

**Fechada em 02/12/2026, 06h40, antes de qualquer achado do placar ser visto por juiz.** Decisões do autor às 06h33
(juiz) e 06h40 (desenho). Onde diverge de `mecanica.md` §3 "T1", da E1 §2 ou da E2, vale esta emenda. T2 e T3 seguem
a E3.

## 0. Por quê

O Carbon saiu (agy em 1 % da cota semanal até ~07/12; E3 §0.1) e a fusão Astra × Carbon perdeu um fusor. Na avaliação
do autor, o Opus era o único agente disponível com volume e capacidade suficientes para esse julgamento. A T1 tem ~480
achados; julgá-los à mão não cabe.

## 1. Juiz

- **Um juiz só: Opus 5.5 (`claude-opus-5-5`, esforço `high`) no Claude Code, em sessão nova por chamada**, com as
  ferramentas só de leitura (`Read`, `Grep`, `Glob`) e o snapshot do repo montado só leitura (como na E2).
- **O coordenador não julga.** A sessão coordenadora (também Opus) não verifica achado, não funde e não desempata:
  ela leu o resumo de uma entrega da T1 (6ª exposição, diário de 01/12 18h30). Os juízes não herdam esse contexto.
- **Uma sessão por chamada** (autor, 06h40; contra a recomendação de duas sessões independentes):
  - fusão: a partição de UMA sessão Opus por pré-grupo é a partição final (sai o "junta só se os dois juntarem");
  - verificação: um veredito por cluster, B1 e B2 na mesma sessão como na E1 §2.1. Sai a ENEM, sai a maioria de três
    e sai o desempate pelo autor (mecânica §3 T1.4): não há segundo veredito com que discordar.

## 2. O que muda no pacote do juiz

- **A gravidade alegada pelo competidor sai** dos achados que chegam ao juiz (fusão e verificação). O juiz dá a
  gravidade olhando o código; a ênfase de quem escreveu deixa de ser âncora. Os demais campos do schema seguem.
- Ids neutros por repo, ordem sorteada (semente 20261201), blocos de dado com nonce: como na E1/E2.

## 3. O que fica

- Pré-grupos por script (mesmo arquivo, ±10 linhas); verificação em dois tempos (B1 sem gabarito, B2 com os fósseis);
  pontuação da mecânica §3 T1.5 com os casos de borda da E1 §2.5 (sem o da maioria de três, que perde objeto);
  Q1 = média dos três repos.
- **Palpite de família** depois de todos os vereditos gravados: o Opus, em sessão nova, palpita a família autora de
  uma amostra de clusters de uma família só (teste de cegamento do juiz, como na calibração: Fable 6/6). Medida
  reportada, sem efeito na nota.

## 3a. Medidas reportadas (autor, 06h37: total de achados possíveis e de falsos positivos)

Por repo e no total, com a tabela por braço. Moldura: detecção com localização (como o CAD em mamografia, análise
FROC), em que a especificidade é indefinida (os verdadeiros negativos não são enumeráveis).

- **Pool deduplicado:** nº de clusters por veredito (V, F, incerto) e nº de clusters V não fósseis, simples e
  ponderado por gravidade (8/4/2/1). É o "total de achados possíveis" conhecido: o padrão de referência composto.
- **Por braço:** achados brutos; clusters distintos; VP (clusters V, fósseis incluídos); **FP** (clusters F);
  incertos; **sensibilidade de pool** (= `recall_pool`, simples e ponderada); **sensibilidade nos fósseis** (padrão
  de referência externo, n = 5 em dois repos); **VPP** (= `precisao`, VP ÷ (VP + FP)); **FP por repo**; e
  achados únicos (clusters V que só aquele braço achou).
- **Gravidade (autor, 06h47):** VP por nível do juiz (quantos críticos, altos, médios e baixos cada braço achou); e
  **calibração da gravidade alegada** pelo competidor contra a do juiz, por achado em cluster V: exatos, inflados,
  subestimados, diferença média em níveis e kappa ponderado quadrático. Só é medida limpa porque o juiz não vê a
  gravidade alegada (§2).
- **Viés declarado:** o pool é de incorporação (cada braço compõe o padrão contra o qual é medido) e subestima o
  total real de bugs (Zobel, 1998); a sensibilidade nos fósseis é a única absoluta. FP e VPP dependem do veredito
  do juiz único (§4).

## 4. Análise e limitações declaradas

- **Empate técnico** na T1: diferença < 5 pontos ou IC bootstrap de 95 % cruzando zero (reamostragem de repos e de
  clusters). **Margem A/B (autor, 06h40): 5 pontos**, igual ao empate técnico; nenhuma exigência extra para Fable ou
  Opus vencerem.
- **Conflito do juiz, sem medida:** o juiz é o modelo do braço B e da família do braço A. Não há auditoria humana dos
  vereditos (decisão do autor, 06h40; a recomendação era 20 vereditos estratificados por família, às cegas) nem
  segundo juiz de outra família. O placar da T1 entre A/B e os demais reflete o veredito de um juiz da família de
  dois competidores, sem conferência independente. Atenuante: na T1 o veredito exige evidência no código (arquivo,
  linhas, mecanismo), menos sujeita a gosto que T2/T3. Recall de fósseis é o componente menos dependente do juiz
  (o gabarito é fixo; o casamento ainda é do juiz).
- Sem medida de ruído do juiz (uma sessão por chamada).
