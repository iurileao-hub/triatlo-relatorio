# Emenda E5 — T1: segundo juiz (Sol) e, quando houver cota, terceiro (Neon)

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e falas literais e motivos pessoais viraram descrição neutra.

**Aberta em 03/12/2026, 06h22 (decisão do autor).** Parte 1 fechada antes do primeiro veredito do Sol.
Parte 2 (combinação, fusão, chave) fechada pelo autor em 03/12, com a verificação do Sol em curso e **antes de
qualquer
veredito ou contagem do Sol ser lido**. Onde diverge da E4 §1 e §4, vale esta emenda.

## 0. Por quê e o que já se sabia (declaração de tempo)

- Motivo: uma comunicação do coordenador de 03/12 apontou que o juiz único da T1 é da família de dois competidores (E4
  §4).
- **Esta emenda é posterior** aos vereditos do Opus e às contagens agregadas deles, já lidas (268 clusters: V 255,
  F 11, incerto 2; fósseis 3/5; palpite de família com sinal fraco na própria família, 6/8). **É anterior à chave**:
  ninguém sabe a nota de nenhum braço. O placar da E4 (só Opus) será publicado ao lado do novo, qualquer que seja.

## 1. Juízes

- **Sol (`gpt-6.2-sol`, esforço high, Codex)** verifica **todos** os 268 clusters da partição travada em 02/12, com os
  mesmos prompts B1 e B2 da E1/E4, sem gravidade alegada, sem ver veredito algum do Opus; ordem sorteada própria
  (semente 20261201). Uma sessão por cluster. Depois de todos os vereditos, palpite de família na mesma amostra de 45.
- **Neon (`gemini-4-neon-high`, agy)**: idem, se a cota semanal do agy (1 % em 01/12, reset ~07/12) permitir.
- Intenção: um juiz por família (Opus, Sol, Neon). **Nenhum é neutro**: são os braços B, D e F. O que se ganha é poder
  medir se a discordância segue a família do autor. Astra e Carbon ficam fora por cota.
- Assimetria de meios: Opus só com Read/Grep/Glob; Sol com terminal dentro do bwrap (repo só leitura, sem web, com
  varredura de comandos), como na E2 §2.
- Versão do Codex: 0.173.0 (competidores: 0.172.0). Decisão do autor (06h25): usar a versão mais recente (Claude Code
  e agy também mudaram).

## 2. Execução e retomada

Como na E2 §3 (recomeça a chamada do zero após limite de uso; chamada gravada é pulada). Novo: 10 h sem cota numa
chamada interrompem a fila; relançar o mesmo comando retoma dali.

## 3. O que não muda

A partição em clusters é a do Opus (travada). Pontuação da
mecânica §3 T1.5 e margens da E4 §4.

## 4. Combinação (decisão do autor: todos os juízes votam em tudo)

Vale com **os três juízes completos** (268 B1 e 187 B2 cada):

- **Veredito:** maioria de três. Sem maioria (V, F, incerto) → incerto.
- **Gravidade:** mediana dos que deram V; com dois V, a **mais baixa** das duas (espírito da mecânica §3 T1.4).
- **Fóssil:** casa se pelo menos dois juízes casam com o MESMO fóssil. Fóssil casado conta V (regra de 02/12); se a
  maioria do B1 não foi V, conta em `contradicoes_fossil` e fica sem nível de gravidade, peso fora do pool.
- Nota, Q1, empate técnico (5 pontos ou IC cruzando zero) e margem A/B: como na E4, sobre o veredito combinado.

**Sem o Neon** (§6): não há maioria de dois. Q1 de cada braço = **média do Q1 pelo Opus e do Q1 pelo Sol**, com o
bootstrap reamostrando os mesmos repos e clusters para os dois. **Sem o Sol completo**, volta a valer a E4.

## 4a. Sempre publicados, qualquer que seja o resultado

1. O placar da E4 (só Opus) e o de cada juiz sozinho; se o líder muda de juiz para juiz, o texto diz.
2. **Sem o juiz da casa** (sensibilidade): cluster de uma só família julgado pelos outros dois (discordância de
   veredito → incerto; gravidade, a mais baixa); cluster de duas ou mais famílias, como no §4.
3. **Favorecimento da casa**, por juiz J, em clusters de uma só família. Para cada cluster, d = medida de J − média da
   medida dos outros juízes; Δ_J = média de d nos clusters da família de J − média de d nos das outras famílias. Duas
   medidas: V (1/0) e nível de gravidade (não V = 0; baixo 1 … crítico 4). IC 95 % por bootstrap de clusters. Positivo
   = J é mais generoso com a própria casa do que os outros juízes são. **Limite:** com todos de bandeira, Δ é
   relativo; dois juízes com o mesmo viés não se denunciam.
4. Concordância entre juízes em V (taxa e AC1 de Gwet, porque a prevalência de V perto de 95 % derruba o kappa) e na
   gravidade (kappa ponderado quadrático).
5. Palpite de família do Sol e do Neon (mesma amostra de 45), ao lado do Opus.

## 5. Segunda fusão, só como sensibilidade

O Sol refaz as 97 fusões dos mesmos pré-grupos (prompt A). A partição do Opus **continua valendo**. Reportado: fração
dos pares de achados (dentro do pré-grupo) em que os dois concordam; e o placar sobre o **encontro** das partições
(juntos só se os dois juntam; cada pedaço herda o veredito e o fóssil do cluster de origem). Se o líder mudar, o texto diz.

## 6. Chave

Espera os vereditos completos do Neon **até 10/12/2026, 20h**. Depois disso abre com Opus + Sol. **[Revogado pelo D13, 08/12/2026: sem prazo; a chave espera o Neon completo.]** **Depois de aberta,
nenhum juiz novo entra.** Seguem exigidas as travas do autor na T2 e na T3 (mecânica §6.1).
