# Custo × nota: eficiência dos modelos por tipo de tarefa (`analise/custo_eficiencia.py`)

US$ = preço de API pública da peça que conta no placar (com tentativas falhas entre parênteses quando diferem). Notas de T2/T3 = bruta − penalidade objetiva do placar; coluna Iúri = placar oficial. **Negrito** = fronteira de Pareto daquela fonte de nota (nenhum outro braço é mais barato e melhor ao mesmo tempo). Neon-juiz rodou depois da chave (exploratório). n = 1 peça por braço em T2/T3.

## T1 revisão de código (3 repositórios)

| braço | US$ | min | juízes (combinado) | opus | sol | neon |
|---|---|---|---|---|---|---|
| D Sol 6.2 | 2,21 | 20 | **42,2** | **41,1** | **43,3** | **42,4** |
| F Neon 4 | 8,89 (9,24) | 53 | **42,6** | **42,4** | 40,7 | **43,1** |
| C Astra 6.2 | 10,35 | 27 | **53,5** | **52,0** | **54,5** | **53,3** |
| B Opus 5.5 | 23,36 | 37 | 42,6 | 42,2 | 41,4 | 42,4 |
| E Carbon 4 | 24,52 (29,32) | 93 | 40,1 | 37,9 | 38,1 | 40,4 |
| A Fable 5.2 | 66,10 (94,29) | 52 | 49,6 | 50,2 | 47,2 | 50,1 |

## T2 infográfico

| braço | US$ | min | Iúri | opus | sol | neon | média juízes-modelo | média geral |
|---|---|---|---|---|---|---|---|---|
| D Sol 6.2 | 0,95 | 20 | **52,8** | **54,0** | **72,8** | **66,5** | **64,4** | **61,5** |
| C Astra 6.2 | 2,37 | 9 | 37,8 | **72,8** | **79,0** | **79,0** | **76,9** | **67,1** |
| E Carbon 4 | 4,50 (4,70) | 63 | **72,5** | 65,0 | 68,8 | 73,8 | 69,2 | **70,0** |
| F Neon 4 | 7,63 | 50 | 71,0 | 59,8 | 63,5 | 64,8 | 62,7 | 64,8 |
| B Opus 5.5 | 7,80 | 31 | **83,8** | **82,5** | **88,8** | **83,8** | **85,0** | **84,7** |
| A Fable 5.2 | 22,70 | 57 | **91,5** | **99,0** | **91,5** | **97,8** | **96,1** | **94,9** |

## T3 aula

| braço | US$ | min | Iúri | opus | sol | neon | média juízes-modelo | média geral |
|---|---|---|---|---|---|---|---|---|
| D Sol 6.2 | 0,46 | 7 | **57,5** | **81,2** | **87,5** | **80,0** | **82,9** | **76,6** |
| C Astra 6.2 | 1,21 | 7 | **58,8** | **85,0** | **93,8** | **82,5** | **87,1** | **80,0** |
| F Neon 4 | 1,82 | 15 | **93,8** | 65,0 | 71,2 | 72,5 | 69,6 | 75,6 |
| B Opus 5.5 | 3,03 | 12 | 90,0 | **86,2** | 71,2 | 82,5 | 80,0 | **82,5** |
| E Carbon 4 | 3,04 | 35 | 83,8 | 65,0 | 77,5 | 80,0 | 74,2 | 76,6 |
| A Fable 5.2 | 5,73 | 15 | 87,5 | **87,5** | 71,2 | **86,2** | 81,7 | **83,1** |

## Custo por repositório na T1 (US$ que contam)

| braço | repo-pequeno | repo-medio | repo-grande |
|---|---|---|---|
| A Fable 5.2 | 7,94 | 9,84 | 48,31 |
| B Opus 5.5 | 2,07 | 3,51 | 17,77 |
| C Astra 6.2 | 1,91 | 3,87 | 4,57 |
| D Sol 6.2 | 0,44 | 0,81 | 0,96 |
| E Carbon 4 | 3,93 | 9,20 | 11,38 |
| F Neon 4 | 2,51 | 3,33 | 3,04 |

## Estabilidade do custo entre réplicas (T3; execuções concluídas com gasto, placar e fora)

| braço | US$ por réplica |
|---|---|
| A Fable 5.2 | 5,73, 7,04 |
| B Opus 5.5 | 3,03, 2,79, 3,36 |
| C Astra 6.2 | 1,21 |
| D Sol 6.2 | 0,46, 0,47, 0,42 |
| E Carbon 4 | 3,04 |
| F Neon 4 | 1,82, 2,06 |

## Juízes: custo, tokens e concordância com Iúri

Tokens por chamada em milhares: entrada nova (inclui escrita de cache), entrada lida do cache, saída (com raciocínio). τ-b = régua da E6: nota bruta do juiz × ordem de Iúri (sem a penalidade objetiva, que é comum aos dois e inflaria a concordância).

| fase | juiz | chamadas | US$/chamada | entrada nova | cache | saída | τ T2 | τ T3 |
|---|---|---|---|---|---|---|---|---|
| E6 | neon | 30 | 0,540 | 69,7 | 207,3 | 20,0 | 0,30 | -0,07 |
| E6 | opus | 30 | 0,353 | 29,3 | 30,3 | 5,7 | 0,33 | 0,00 |
| E6 | sol | 30 | 0,116 | 40,4 | 87,6 | 2,6 | 0,07 | -0,75 |
| T1 verificação | neon | 268 | 0,428 | 79,5 | 336,5 | 9,3 | — | — |
| T1 verificação | opus | 268 | 0,215 | 18,6 | 74,4 | 2,6 | — | — |
| T1 verificação | sol | 268 | 0,083 | 29,3 | 114,2 | 1,2 | — | — |

## AV1 T2: Astra 6.2 (G) × 6.3 (H), custo e nota por peça

| peça | versão | US$ | Iúri | Opus |
|---|---|---|---|---|
| av1-t2-G-r1 | 6.2 | 1,78 | 62,5 | 78,8 |
| av1-t2-G-r2 | 6.2 | 1,51 | 58,8 | 80,0 |
| av1-t2-H-r1 | 6.3 | 3,34 | 78,8 | 90,0 |
| av1-t2-H-r2 | 6.3 | 4,15 | 65,0 | 83,8 |
