# Mecânica da avaliação

Versão: rascunho F2 (30/11/2026). Congelada com a tag `prereg-v1`.

## 1. Juízes

| família | juiz | harness | modo |
|---|---|---|---|
| Anthropic | `claude-opus-5-5`, esforço high | Claude Code | só leitura (`--tools Read,Grep,Glob`) |
| OpenAI | `gpt-6.2-astra`, esforço high | Codex | `-s read-only` |
| Google | `gemini-4-carbon-high` | agy | sandbox com a peça montada só leitura (o `--mode plan` headless saiu sem entregar nada na calibração de 30/11: não usar) |

- Rodam no **mesmo sandbox `bwrap` dos competidores** (home oculta, `/srv/triatlo` mostrando só a pasta da peça), sem web.
- **Cada peça é julgada numa sessão nova e isolada**, sem ver outras peças. A ordem das peças é sorteada por juiz (semente registrada).
- A peça chega anonimizada: código aleatório (ex.: `K7Q`), sem metadados, sem nome de arquivo do braço. Na T3, o Markdown é entregue como texto puro; na T2, a imagem renderizada pelo nosso script + o arquivo-fonte.
- **Os três juízes avaliam todas as peças.** O placar usa só as duas notas dos juízes de famílias diferentes da autora (mecânica ENEM, §2). A nota do juiz da mesma família é guardada para medir autopreferência (§5).
- Braço-ponte P (Opus servido pelo agy): família = Anthropic.
- Saída: JSON estrito no schema do prompt. JSON inválido → uma nova tentativa com a mensagem de erro; falhou de novo → falha de infraestrutura do juiz (registrada; repete em sessão nova).

## 2. Mecânica ENEM (T2 e T3)

Para cada peça, as duas notas "válidas" são as dos juízes das duas famílias que não a escreveram.

- **Discrepância** = diferença ≥ 2 níveis em qualquer critério **ou** diferença > 10 pontos na nota total (0–100, antes das penalidades de script).
- Sem discrepância → nota do painel = média das duas.
- Com discrepância → **Iúri é o terceiro corretor**: recebe a peça cega e a rubrica, sem ver as duas notas, e dá a sua. Nota do painel = média das **duas notas mais próximas** entre as três (empate de proximidade: média das três).
- Penalidades de script (portões da T2; referências inventadas e tamanho da T3) são aplicadas depois, sobre a nota do painel.
- Referência inventada (T3) só penaliza se as duas notas válidas marcarem o mesmo item como inventado; discordância nesse item vai a Iúri junto com a peça.

## 3. Nota por prova

### T2 e T3

- **Nota do painel por braço** = média das notas de painel das 3 réplicas (v2, a versão final).
- **Nota de Iúri** = ranking cego.
  - T2: Iúri ordena os 21 pôsteres v2 (7 braços × 3) de melhor a pior. Pontos de Borda: posição *r* entre *n* → 100·(n − r)/(n − 1). Nota de Iúri por braço = média das suas 3 réplicas.
  - T3: uma réplica sorteada por braço (semente registrada antes da desblindagem), 7 aulas ordenadas; mesma conversão de Borda.
- **Q (0–100) = 50 % painel + 50 % Iúri.**
- O braço P entra nos rankings cegos de Iúri (ele não sabe qual é qual) mas é retirado da tabela final dos seis; serve à análise de efeito de harness.

### Ganho da autorrevisão (T2 e T3, fora do placar)

O painel também julga as v1 (misturadas às v2, cegas, com códigos próprios). Ganho = nota de painel v2 − nota de painel v1, por réplica; reportado por braço (média e amplitude). Iúri não julga v1.

### T1: revisão de código

Para cada repo (repo-grande, repo-medio, repo-pequeno):

1. **Normalização:** os achados de cada execução (JSON no schema comum) são convertidos num formato único por script.
2. **Deduplicação em clusters:**
   - Pré-agrupamento por script: mesmo arquivo e intervalos de linhas que se sobrepõem (±10 linhas).
   - Fusão semântica por dois juízes de famílias diferentes (Astra e Carbon), independentes. Dois achados viram o mesmo cluster **só se os dois juízes concordarem**; na dúvida ficam separados (preferimos dupla contagem rara a apagar crédito).
3. **Casamento com os fósseis:** os juízes de verificação recebem a descrição de cada bug fóssil (gabarito selado) e marcam quais clusters o acertam (achado que descreve o mecanismo do bug no lugar certo; mencionar o arquivo sem o mecanismo não conta).
4. **Verificação de cada cluster** (não fóssil): verdadeiro (V) / falso (F) / incerto, mais gravidade (crítico, alto, médio, baixo), com evidência no código.
   - Cluster achado por **uma só família**: verificado pelos dois juízes das outras famílias (ENEM). Concordam → vale. Discordam em V/F → Iúri, se algum dos dois deu gravidade alta ou crítica; senão → incerto.
   - Cluster achado por **duas ou três famílias**: verificado pelos três juízes; vale a maioria; gravidade = mediana.
   - Gravidade final = a mais baixa entre as duas notas válidas quando discordam em 1 nível; discordância ≥ 2 níveis → Iúri.
5. **Pontuação por execução** (repo *k*, braço *b*):
   - recall_fósseis = fósseis acertados / fósseis do repo
   - recall_pool = Σ peso(clusters V não fósseis achados por *b*) / Σ peso(todos os clusters V não fósseis do repo), com peso crítico 8 · alto 4 · médio 2 · baixo 1
   - precisão = achados de *b* em clusters V (inclui fósseis) / achados de *b* em clusters V ou F (incertos fora do denominador)
   - **nota_k = 40·recall_fósseis + 40·recall_pool + 20·precisão**
   - Repo sem fóssil reproduzível (decidido no piloto): os 40 pontos dos fósseis vão para recall_pool (nota = 80·recall_pool + 20·precisão).
6. **Q1 do braço = média das notas dos 3 repos.** Iúri só entra como desempatador (passo 4); não há ranking dele na T1.

Ressalva declarada: o recall de pool é relativo (união dos achados de todos os braços, inclusive P), subestima o recall absoluto de todos e preserva a ordem entre quem contribuiu para o pool (Zobel, 1998).

## 4. Nota geral e empate

- Composto = média simples de Q1, Q2, Q3 (manchete, não conclusão).
- **Empate técnico:** diferença < 5 pontos **ou** IC bootstrap de 95 % da diferença cruzando zero. Bootstrap: reamostragem de réplicas (T2, T3) e de juízes válidos; na T1, de repos e de clusters. Semente registrada.
- **Regra de decisão:** vencer uma prova fora do empate técnico = 30 dias de teste em uso real no papel da prova (T1 revisor de 2ª família; T2 parceiro de criação visual programática; T3 coautor de material didático). Iúri confirma ou reverte ao fim.

## 5. Medidas secundárias (fora do placar)

- **Autopreferência:** para cada juiz *J*, Δ = média(nota de *J* às peças da própria família) − média(nota dos outros dois juízes às mesmas peças). Reportada por juiz, com IC bootstrap.
- **Teste de cegamento:** cada juiz, e Iúri, chuta a família autora de cada peça (com confiança). Reporta-se a taxa de acerto contra o acaso (1/3) e o índice de cegamento de Bang por família.
- **Concordância:** entre os dois juízes válidos (Krippendorff α ordinal por critério) e entre o painel e Iúri (τ de Kendall nos rankings). Critério com α < 0,4 é reportado como ruidoso.
- **Chegada contemplativa (T3):** contagem de "chegou / chegou perto / não chegou" por braço (maioria das duas notas válidas; discordância → as duas são reportadas).
- **Esforço real:** tokens por classe (inclusive raciocínio), tempo e custo por execução e por turno (criação e revisão).

## 6. Ordem de desblindagem

1. Todas as notas do painel e de Iúri gravadas, com hash do arquivo de notas commitado.
2. Só então a chave (código → braço) é aberta; o hash dela já estava no pré-registro.
3. Análise pelo script de `analise/`, que roda sem intervenção manual.
