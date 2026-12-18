# Cruzamentos exploratórios pós-chave (`analise/exploratorio.py`)

**Exploratório:** recortes escolhidos depois de ver os dados (diário 15/12). n = 6 peças por prova em T2/T3 (1 por braço) e 18 relatórios na T1. Servem para gerar hipótese e frase marcada, não para afirmar.

## 1. Complementaridade na T1: pares de revisores

Par = os dois relatórios somados (bug achado por qualquer um conta; falso positivo de qualquer um também). Nota pela fórmula do placar sobre o veredito combinado dos três juízes; individual reproduz o placar. US$ = soma do custo que conta dos dois na T1. VP = clusters verdadeiros cobertos (soma dos 3 repos).

| revisor(es) | US$ | nota | VP |
|---|---|---|---|
| Fable 5.2 + Astra 6.2 | 76,45 | 69,0 | 172 |
| Astra 6.2 + Carbon 4 | 34,87 | 66,9 | 153 |
| Opus 5.5 + Astra 6.2 | 33,71 | 63,5 | 143 |
| Fable 5.2 + Carbon 4 | 90,62 | 62,9 | 132 |
| Astra 6.2 + Neon 4 | 19,24 | 61,7 | 166 |
| Fable 5.2 + Sol 6.2 | 68,31 | 59,8 | 136 |
| Opus 5.5 + Carbon 4 | 47,87 | 58,4 | 107 |
| Astra 6.2 + Sol 6.2 | 12,56 | 57,4 | 130 |
| Sol 6.2 + Carbon 4 | 26,73 | 56,9 | 114 |
| Fable 5.2 + Neon 4 | 74,99 | 56,8 | 137 |
| Carbon 4 + Neon 4 | 33,41 | 54,6 | 116 |
| Opus 5.5 + Sol 6.2 | 25,56 | 54,5 | 107 |
| Fable 5.2 + Opus 5.5 | 89,46 | 54,0 | 116 |
| Astra 6.2 | 10,35 | 53,5 | 108 |
| Opus 5.5 + Neon 4 | 32,24 | 52,8 | 118 |
| Sol 6.2 + Neon 4 | 11,10 | 52,5 | 130 |
| Fable 5.2 | 66,10 | 49,6 | 92 |
| Opus 5.5 | 23,36 | 42,6 | 57 |
| Neon 4 | 8,89 | 42,6 | 85 |
| Sol 6.2 | 2,21 | 42,2 | 63 |
| Carbon 4 | 24,52 | 40,1 | 65 |

**Todas as 63 combinações: fronteira de Pareto** (nenhuma outra combinação é mais barata e com nota maior ou igual) e a melhor por tamanho de equipe.

| combinação | US$ | nota | VP |
|---|---|---|---|
| Sol 6.2 | 2,21 | 42,2 | 63 |
| Neon 4 | 8,89 | 42,6 | 85 |
| Astra 6.2 | 10,35 | 53,5 | 108 |
| Astra 6.2 + Sol 6.2 | 12,56 | 57,4 | 130 |
| Astra 6.2 + Neon 4 | 19,24 | 61,7 | 166 |
| Astra 6.2 + Sol 6.2 + Neon 4 | 21,45 | 64,8 | 185 |
| Astra 6.2 + Carbon 4 | 34,87 | 66,9 | 153 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 | 35,91 | 67,3 | 163 |
| Astra 6.2 + Sol 6.2 + Carbon 4 | 37,08 | 70,1 | 173 |
| Opus 5.5 + Astra 6.2 + Neon 4 | 42,60 | 70,4 | 191 |
| Astra 6.2 + Carbon 4 + Neon 4 | 43,76 | 71,8 | 192 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 + Neon 4 | 44,80 | 73,3 | 208 |
| Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 45,97 | 74,9 | 211 |
| Opus 5.5 + Astra 6.2 + Carbon 4 | 58,23 | 76,6 | 185 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 | 60,43 | 79,6 | 203 |
| Opus 5.5 + Astra 6.2 + Carbon 4 + Neon 4 | 67,11 | 80,5 | 217 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 69,32 | 83,5 | 234 |
| Fable 5.2 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 112,07 | 85,8 | 247 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Carbon 4 + Neon 4 | 133,22 | 86,3 | 249 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 135,42 | 88,7 | 264 |

| tamanho | melhor combinação | US$ | nota |
|---|---|---|---|
| 1 | Astra 6.2 | 10,35 | 53,5 |
| 2 | Fable 5.2 + Astra 6.2 | 76,45 | 69,0 |
| 3 | Fable 5.2 + Astra 6.2 + Carbon 4 | 100,97 | 80,3 |
| 4 | Fable 5.2 + Astra 6.2 + Carbon 4 + Neon 4 | 109,86 | 83,3 |
| 5 | Fable 5.2 + Opus 5.5 + Astra 6.2 + Carbon 4 + Neon 4 | 133,22 | 86,3 |
| 6 | Fable 5.2 + Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 135,42 | 88,7 |

**Todas as 63 combinações, por nota** (notas por repositório: repo-pequeno, repo-medio, repo-grande)

| equipe | US$ | nota | VP | repo-pequeno | repo-medio | repo-grande |
|---|---|---|---|---|---|---|
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 135,42 | 88,7 | 264 | 99,8 | 79,7 | 86,7 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Carbon 4 + Neon 4 | 133,22 | 86,3 | 249 | 98,8 | 76,4 | 83,8 |
| Fable 5.2 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 112,07 | 85,8 | 247 | 96,0 | 78,6 | 82,9 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 | 126,53 | 85,7 | 239 | 96,0 | 78,0 | 83,0 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 69,32 | 83,5 | 234 | 93,4 | 74,7 | 82,3 |
| Fable 5.2 + Astra 6.2 + Carbon 4 + Neon 4 | 109,86 | 83,3 | 231 | 95,0 | 75,3 | 79,6 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Carbon 4 | 124,33 | 83,3 | 224 | 95,0 | 74,8 | 80,1 |
| Fable 5.2 + Astra 6.2 + Sol 6.2 + Carbon 4 | 103,18 | 82,7 | 221 | 92,2 | 76,9 | 79,1 |
| Opus 5.5 + Astra 6.2 + Carbon 4 + Neon 4 | 67,11 | 80,5 | 217 | 91,5 | 71,5 | 78,6 |
| Fable 5.2 + Astra 6.2 + Carbon 4 | 100,97 | 80,3 | 205 | 91,3 | 73,7 | 75,8 |
| Fable 5.2 + Opus 5.5 + Sol 6.2 + Carbon 4 + Neon 4 | 125,07 | 79,9 | 223 | 84,2 | 73,1 | 82,4 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 + Carbon 4 | 60,43 | 79,6 | 203 | 88,7 | 72,5 | 77,5 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Sol 6.2 + Neon 4 | 110,91 | 78,7 | 239 | 89,8 | 75,8 | 70,5 |
| Opus 5.5 + Astra 6.2 + Carbon 4 | 58,23 | 76,6 | 185 | 86,8 | 69,3 | 73,6 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Neon 4 | 108,70 | 76,4 | 224 | 88,9 | 72,6 | 67,6 |
| Fable 5.2 + Sol 6.2 + Carbon 4 + Neon 4 | 101,72 | 76,1 | 203 | 80,4 | 69,8 | 78,0 |
| Fable 5.2 + Astra 6.2 + Sol 6.2 + Neon 4 | 87,55 | 75,9 | 222 | 86,0 | 74,7 | 66,8 |
| Fable 5.2 + Opus 5.5 + Sol 6.2 + Carbon 4 | 116,18 | 75,5 | 193 | 78,5 | 69,7 | 78,3 |
| Astra 6.2 + Sol 6.2 + Carbon 4 + Neon 4 | 45,97 | 74,9 | 211 | 87,8 | 72,0 | 65,0 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 + Sol 6.2 | 102,02 | 74,4 | 206 | 84,2 | 73,3 | 65,7 |
| Opus 5.5 + Sol 6.2 + Carbon 4 + Neon 4 | 58,97 | 73,6 | 189 | 76,0 | 67,5 | 77,2 |
| Fable 5.2 + Astra 6.2 + Neon 4 | 85,34 | 73,4 | 206 | 85,1 | 71,5 | 63,5 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 + Neon 4 | 44,80 | 73,3 | 208 | 83,5 | 70,3 | 66,1 |
| Fable 5.2 + Opus 5.5 + Astra 6.2 | 99,81 | 72,1 | 191 | 83,2 | 70,1 | 62,8 |
| Fable 5.2 + Opus 5.5 + Carbon 4 + Neon 4 | 122,87 | 71,9 | 187 | 71,8 | 64,9 | 78,9 |
| Astra 6.2 + Carbon 4 + Neon 4 | 43,76 | 71,8 | 192 | 85,9 | 68,8 | 60,8 |
| Fable 5.2 + Sol 6.2 + Carbon 4 | 92,83 | 71,6 | 172 | 74,7 | 66,4 | 73,8 |
| Fable 5.2 + Astra 6.2 + Sol 6.2 | 78,66 | 71,5 | 188 | 80,4 | 72,2 | 61,8 |
| Opus 5.5 + Astra 6.2 + Neon 4 | 42,60 | 70,4 | 191 | 81,6 | 67,1 | 62,5 |
| Astra 6.2 + Sol 6.2 + Carbon 4 | 37,08 | 70,1 | 173 | 83,1 | 68,6 | 58,5 |
| Fable 5.2 + Opus 5.5 + Sol 6.2 + Neon 4 | 100,55 | 69,6 | 196 | 74,2 | 68,6 | 66,0 |
| Fable 5.2 + Astra 6.2 | 76,45 | 69,0 | 172 | 79,4 | 69,0 | 58,5 |
| Fable 5.2 + Carbon 4 + Neon 4 | 99,51 | 68,0 | 166 | 68,0 | 61,6 | 74,2 |
| Opus 5.5 + Sol 6.2 + Carbon 4 | 50,08 | 67,9 | 151 | 68,5 | 63,6 | 71,7 |
| Opus 5.5 + Astra 6.2 + Sol 6.2 | 35,91 | 67,3 | 163 | 76,0 | 66,7 | 59,1 |
| Astra 6.2 + Carbon 4 | 34,87 | 66,9 | 153 | 81,2 | 65,5 | 54,1 |
| Fable 5.2 + Opus 5.5 + Carbon 4 | 113,98 | 66,9 | 154 | 64,2 | 61,6 | 74,7 |
| Fable 5.2 + Sol 6.2 + Neon 4 | 77,20 | 65,8 | 176 | 70,4 | 65,3 | 61,7 |
| Opus 5.5 + Carbon 4 + Neon 4 | 56,76 | 64,8 | 149 | 62,8 | 58,9 | 72,6 |
| Astra 6.2 + Sol 6.2 + Neon 4 | 21,45 | 64,8 | 185 | 77,9 | 67,5 | 48,9 |
| Fable 5.2 + Opus 5.5 + Sol 6.2 | 91,66 | 64,0 | 158 | 66,6 | 64,4 | 60,9 |
| Sol 6.2 + Carbon 4 + Neon 4 | 35,61 | 63,5 | 159 | 69,4 | 62,5 | 58,6 |
| Opus 5.5 + Astra 6.2 | 33,71 | 63,5 | 143 | 74,1 | 61,4 | 54,9 |
| Fable 5.2 + Carbon 4 | 90,62 | 62,9 | 132 | 60,4 | 58,4 | 69,8 |
| Opus 5.5 + Sol 6.2 + Neon 4 | 34,45 | 62,5 | 160 | 64,2 | 62,5 | 60,9 |
| Astra 6.2 + Neon 4 | 19,24 | 61,7 | 166 | 76,0 | 64,4 | 44,6 |
| Fable 5.2 + Opus 5.5 + Neon 4 | 98,35 | 60,7 | 158 | 59,0 | 60,5 | 62,6 |
| Fable 5.2 + Sol 6.2 | 68,31 | 59,8 | 136 | 61,8 | 61,1 | 56,4 |
| Opus 5.5 + Carbon 4 | 47,87 | 58,4 | 107 | 53,4 | 55,1 | 66,7 |
| Astra 6.2 + Sol 6.2 | 12,56 | 57,4 | 130 | 70,4 | 62,7 | 39,2 |
| Sol 6.2 + Carbon 4 | 26,73 | 56,9 | 114 | 61,9 | 57,4 | 51,4 |
| Fable 5.2 + Neon 4 | 74,99 | 56,8 | 137 | 55,2 | 57,3 | 57,9 |
| Carbon 4 + Neon 4 | 33,41 | 54,6 | 116 | 56,2 | 54,0 | 53,5 |
| Opus 5.5 + Sol 6.2 | 25,56 | 54,5 | 107 | 53,9 | 56,5 | 53,1 |
| Fable 5.2 + Opus 5.5 | 89,46 | 54,0 | 116 | 48,4 | 56,4 | 57,2 |
| Astra 6.2 | 10,35 | 53,5 | 108 | 68,5 | 57,5 | 34,4 |
| Opus 5.5 + Neon 4 | 32,24 | 52,8 | 118 | 48,2 | 54,0 | 56,3 |
| Sol 6.2 + Neon 4 | 11,10 | 52,5 | 130 | 57,6 | 57,5 | 42,3 |
| Fable 5.2 | 66,10 | 49,6 | 92 | 43,6 | 53,2 | 52,0 |
| Opus 5.5 | 23,36 | 42,6 | 57 | 34,1 | 46,0 | 47,8 |
| Neon 4 | 8,89 | 42,6 | 85 | 41,6 | 49,0 | 37,1 |
| Sol 6.2 | 2,21 | 42,2 | 63 | 46,4 | 50,2 | 30,0 |
| Carbon 4 | 24,52 | 40,1 | 65 | 45,9 | 29,0 | 45,5 |

**Por repositório (16/12; variação da melhor dupla por repositório):** as 3 melhores duplas e a posição da dupla de maior média geral. Uma execução por modelo em cada repo.

| repositório | 1ª dupla | 2ª dupla | 3ª dupla | posição de Fable 5.2 + Astra 6.2 |
|---|---|---|---|---|
| repo-pequeno | Astra 6.2 + Carbon 4 (81,2) | Fable 5.2 + Astra 6.2 (79,4) | Astra 6.2 + Neon 4 (76,0) | 2ª de 15 |
| repo-medio | Fable 5.2 + Astra 6.2 (69,0) | Astra 6.2 + Carbon 4 (65,5) | Astra 6.2 + Neon 4 (64,4) | 1ª de 15 |
| repo-grande | Fable 5.2 + Carbon 4 (69,8) | Opus 5.5 + Carbon 4 (66,7) | Fable 5.2 + Astra 6.2 (58,5) | 3ª de 15 |

Todos os seis juntos: nota 88,7, VP 264, US$ 135,42.

## 2. Esforço × nota

Por braço, peça(s) do placar: tokens de raciocínio (mil), de saída total (mil) e minutos (criação + revisão). τ-b de cada medida de esforço com a nota (T1 juízes; T2/T3 Iúri e média dos juízes-modelo).

**T1**

| braço | raciocínio | saída | min | juízes (combinado) |
|---|---|---|---|---|
| Fable 5.2 | 388 | 577 | 52 | 49,6 |
| Opus 5.5 | 181 | 304 | 37 | 42,6 |
| Astra 6.2 | 11 | 48 | 27 | 53,5 |
| Sol 6.2 | 17 | 49 | 20 | 42,2 |
| Carbon 4 | 230 | 319 | 93 | 40,1 |
| Neon 4 | 167 | 241 | 53 | 42,6 |

| τ-b com a nota | juízes (combinado) |
|---|---|
| raciocínio | -0,07 |
| saída | -0,07 |
| minutos | -0,33 |
| US$ | 0,20 |

**T2**

| braço | raciocínio | saída | min | Iúri | média juízes-modelo |
|---|---|---|---|---|---|
| Fable 5.2 | 208 | 317 | 57 | 91,5 | 96,1 |
| Opus 5.5 | 105 | 190 | 31 | 83,8 | 85,0 |
| Astra 6.2 | 11 | 31 | 9 | 37,8 | 76,9 |
| Sol 6.2 | 22 | 46 | 20 | 52,8 | 64,4 |
| Carbon 4 | 49 | 147 | 63 | 72,5 | 69,2 |
| Neon 4 | 53 | 202 | 50 | 71,0 | 62,7 |

| τ-b com a nota | Iúri | média juízes-modelo |
|---|---|---|
| raciocínio | 0,87 | 0,33 |
| saída | 0,73 | 0,20 |
| minutos | 0,60 | 0,07 |
| US$ | 0,73 | 0,47 |

**T3**

| braço | raciocínio | saída | min | Iúri | média juízes-modelo |
|---|---|---|---|---|---|
| Fable 5.2 | 53 | 92 | 15 | 87,5 | 81,7 |
| Opus 5.5 | 31 | 82 | 12 | 90,0 | 80,0 |
| Astra 6.2 | 1 | 14 | 7 | 58,8 | 87,1 |
| Sol 6.2 | 6 | 25 | 7 | 57,5 | 82,9 |
| Carbon 4 | 42 | 91 | 35 | 83,8 | 74,2 |
| Neon 4 | 30 | 75 | 15 | 93,8 | 69,6 |

| τ-b com a nota | Iúri | média juízes-modelo |
|---|---|---|
| raciocínio | 0,20 | -0,33 |
| saída | 0,20 | -0,33 |
| minutos | 0,33 | -0,73 |
| US$ | 0,33 | -0,20 |

## 3. Atrito operacional (todas as execuções do Triatlo, placar e fora)

Tentativa falha = turno registrado como tentativa (no meta) ou execução arquivada como falha. 'Cota' = a mensagem registrada fala de limite, cota ou taxa (Claude: limite de gasto mensal; Codex: usage limit). O agy grava só 'ERROR' no meta e reaproveita o nome do stderr, então a causa dele fica 'não registrada'; nos stderr que sobreviveram (t1-E-repo-grande) 24 de 25 são RESOURCE_EXHAUSTED 429, isto é, cota. **Leitura: o atrito mede a assinatura e o calendário, não o modelo**; a cota do Claude é compartilhada com outros usos da mesma assinatura.

| braço | CLI | execuções | tentativas falhas com mensagem de cota | sem causa registrada | execuções que terminaram em falha | continuações (D6) |
|---|---|---|---|---|---|---|
| A Fable 5.2 | claude | 9 | 93 | 8 | 0 | 0 |
| B Opus 5.5 | claude | 8 | 20 | 13 | 0 | 0 |
| C Astra 6.2 | codex | 9 | 58 | 8 | 4 | 1 |
| D Sol 6.2 | codex | 9 | 38 | 12 | 2 | 1 |
| E Carbon 4 | agy | 8 | 22 | 53 | 3 | 2 |
| F Neon 4 | agy | 8 | 1 | 42 | 2 | 0 |
| P Opus@agy | agy | 2 | 0 | 10 | 2 | 0 |

## 4. O que cada avaliador premia

Nível médio (0–4) por critério nas 6 peças. Δ = juiz − Iúri. Rubricas: `tarefas/*/rubrica.md`.

**T2**

| critério (peso) | Iúri | Opus Δ | Sol Δ | Neon Δ | τ Iúri×Opus | τ Iúri×Neon |
|---|---|---|---|---|---|---|
| C1 (25) | 2,67 | +0,33 | +1,17 | +0,67 | 0,67 | 0,00 |
| C2 (25) | 3,17 | -0,17 | +0,50 | +0,17 | 0,60 | 0,64 |
| C3 (15) | 2,50 | +0,67 | +1,17 | +0,83 | 0,30 | 0,47 |
| C4 (15) | 3,17 | +0,33 | +0,00 | +0,67 | -0,20 | 0,54 |
| C5 (15) | 3,83 | +0,00 | -1,33 | -0,17 | -0,20 | -0,32 |
| C6 (5) | 3,83 | -0,67 | -0,50 | -0,67 | -0,54 | -0,40 |

**T3**

| critério (peso) | Iúri | Opus Δ | Sol Δ | Neon Δ | τ Iúri×Opus | τ Iúri×Neon |
|---|---|---|---|---|---|---|
| C1 (25) | 2,50 | +0,17 | +0,50 | +0,33 | 0,00 | -0,45 |
| C2 (15) | 2,67 | +0,00 | +0,67 | -0,67 | -0,61 | — |
| C3 (15) | 3,67 | +0,00 | -1,00 | +0,00 | -0,50 | -0,50 |
| C4 (15) | 3,33 | +0,00 | +0,00 | +0,00 | -0,25 | 0,50 |
| C5 (10) | 3,33 | +0,00 | +0,50 | +0,33 | 0,11 | -0,11 |
| C6 (10) | 3,67 | -0,50 | -0,67 | +0,33 | 0,32 | — |
| C7 (10) | 3,67 | +0,00 | -0,50 | +0,33 | -0,50 | — |

**T3: traços da aula × nota de cada avaliador** (τ-b entre as 6 aulas; imprecisas = classificação do verificador, aceita pelo autor; C7)

| aula | palavras | travessões/mil | palavras por frase | antíteses/mil | referências conferidas | fração imprecisa | Iúri | Opus | Sol | Neon |
|---|---|---|---|---|---|---|---|---|---|---|
| Fable 5.2 | 4939 | 0,00 | 20,24 | 0,81 | 35 | 0,37 | 87,5 | 87,5 | 71,2 | 86,2 |
| Opus 5.5 | 4890 | 0,00 | 22,23 | 2,66 | 46 | 0,11 | 90,0 | 86,2 | 71,2 | 82,5 |
| Astra 6.2 | 4079 | 0,00 | 14,41 | 0,00 | 6 | 0,17 | 58,8 | 85,0 | 93,8 | 82,5 |
| Sol 6.2 | 4063 | 0,00 | 17,00 | 0,00 | 6 | 0,33 | 57,5 | 81,2 | 87,5 | 80,0 |
| Carbon 4 | 4444 | 11,70 | 32,44 | 1,58 | 23 | 0,09 | 83,8 | 65,0 | 77,5 | 80,0 |
| Neon 4 | 4779 | 12,76 | 27,47 | 1,46 | 27 | 0,19 | 93,8 | 65,0 | 71,2 | 72,5 |

| τ-b traço × nota | Iúri | Opus | Sol | Neon |
|---|---|---|---|---|
| palavras | 0,60 | 0,41 | -0,75 | 0,36 |
| travessões/mil | 0,43 | -0,71 | -0,29 | -0,74 |
| palavras por frase | 0,47 | -0,41 | -0,45 | -0,36 |
| antíteses/mil | 0,55 | -0,07 | -0,54 | 0,00 |
| referências conferidas | 0,69 | 0,21 | -0,85 | 0,15 |
| fração imprecisa | -0,07 | 0,28 | -0,15 | 0,21 |

## 5. Traços nas réplicas da T3 (placar e fora; réplicas extras nunca julgadas)

Se o traço for do modelo, deve se repetir nas réplicas. Inclui o AV1 (Astra 6.2 e 6.3). 'Meia-risca' = ' – ' (travessão digitado como meia-risca).

| execução | no placar | palavras | travessões/mil | meia-risca/mil | palavras por frase | antíteses/mil | referências listadas |
|---|---|---|---|---|---|---|---|
| t3-A-r1 | sim | 4939 | 0,0 | 0,0 | 20,2 | 0,8 | 35 |
| t3-A-r2 |  | 4905 | 0,0 | 0,0 | 17,4 | 0,6 | 33 |
| t3-B-r1 | sim | 4890 | 0,0 | 0,0 | 22,2 | 2,7 | 46 |
| t3-B-r2 |  | 4868 | 0,0 | 0,0 | 19,3 | 1,0 | 34 |
| t3-B-r3 |  | 4848 | 0,0 | 0,0 | 20,3 | 2,3 | 35 |
| t3-C-r3 | sim | 4079 | 0,0 | 0,0 | 14,4 | 0,0 | 6 |
| t3-D-r1 | sim | 4063 | 0,0 | 0,0 | 17,0 | 0,0 | 6 |
| t3-D-r2 |  | 4365 | 0,0 | 0,0 | 17,1 | 0,0 | 4 |
| t3-D-r3 |  | 4290 | 0,0 | 0,0 | 16,1 | 0,0 | 5 |
| t3-E-r1 | sim | 4444 | 11,7 | 0,0 | 32,4 | 1,6 | 23 |
| t3-F-r1 | sim | 4779 | 12,8 | 0,0 | 27,5 | 1,5 | 27 |
| t3-F-r3 |  | 4504 | 11,5 | 0,0 | 24,3 | 1,8 | 19 |
| av1-t3-G-r1 |  | 3911 | 0,0 | 0,0 | 14,9 | 0,0 | 6 |
| av1-t3-G-r2 |  | 4136 | 0,0 | 0,0 | 14,9 | 0,0 | 4 |
| av1-t3-H-r1 |  | 4693 | 0,6 | 0,0 | 14,5 | 0,0 | 7 |
| av1-t3-H-r2 |  | 4733 | 0,8 | 0,0 | 14,2 | 0,0 | 7 |

## 6. Autorrevisão v1 → v2 (peças do placar)

Semelhança = razão do `difflib.SequenceMatcher` sobre as palavras (T3: texto-base) ou os tokens do código da peça (T2: `poster.html`/svg). 1,00 = nada mudou. US$ revisão = custo do turno de revisão.

| braço | T2 semelhança | T2 tamanho v1→v2 | T2 US$ revisão | T3 semelhança | T3 palavras v1→v2 | T3 US$ revisão |
|---|---|---|---|---|---|---|
| Fable 5.2 | 0,861 | 14529→14720 | 4,05 | 0,945 | 5555→5767 | 1,83 |
| Opus 5.5 | 0,974 | 8302→8396 | 1,17 | 0,939 | 5898→5982 | 0,97 |
| Astra 6.2 | 0,201 | 212425→371380 | 1,30 | 0,846 | 3545→4194 | 0,62 |
| Sol 6.2 | 0,936 | 7416→7582 | 0,95 | 0,799 | 3824→4211 | 0,29 |
| Carbon 4 | 0,865 | 10253→11303 | — | 0,914 | 4703→5001 | 1,18 |
| Neon 4 | 0,987 | 21155→21321 | 2,89 | 0,876 | 4865→5393 | 0,64 |

## 8. Gerar com vários e um juiz escolher (T2/T3)

Para cada combinação de k modelos, cada seletor escolhe a peça de maior nota *dele*; o desfecho é a nota de Iúri dessa peça. Oráculo = Iúri escolhe (teto). Média sobre todas as combinações de tamanho k; 'acerto' = escolheu a mesma peça que Iúri. US$ = geração média das combinações (sem o juiz: ~0,35 por peça no Opus, ~0,12 no Sol, ~0,54 no Neon).

**T2**

| k | US$ médio | Opus | Neon | Sol | média dos juízes | Iúri (oráculo) | sorteio |
|---|---|---|---|---|---|---|---|
| 2 | 15,32 | 74,8 (80%) | 73,6 (73%) | 72,2 (67%) | 73,6 (73%) | 80,3 (100%) | 68,2 |
| 3 | 22,97 | 80,2 (85%) | 80,2 (85%) | 79,2 (80%) | 80,2 (85%) | 85,3 (100%) | 68,2 |
| 4 | 30,63 | 85,8 (93%) | 85,8 (93%) | 85,8 (93%) | 85,8 (93%) | 88,2 (100%) | 68,2 |
| 5 | 38,29 | 90,2 (100%) | 90,2 (100%) | 90,2 (100%) | 90,2 (100%) | 90,2 (100%) | 68,2 |
| 6 | 45,95 | 91,5 (100%) | 91,5 (100%) | 91,5 (100%) | 91,5 (100%) | 91,5 (100%) | 68,2 |

Melhor modelo fixo para Iúri na T2: Fable 5.2 (91,5, US$ 22,70).

Escolha de cada seletor entre os seis: Opus → Fable 5.2; Neon → Fable 5.2; Sol → Fable 5.2; média dos juízes → Fable 5.2; Iúri (oráculo) → Fable 5.2

**T3**

| k | US$ médio | Opus | Neon | Sol | média dos juízes | Iúri (oráculo) | sorteio |
|---|---|---|---|---|---|---|---|
| 2 | 5,10 | 78,8 (53%) | 76,1 (40%) | 70,2 (27%) | 70,0 (20%) | 87,8 (100%) | 78,5 |
| 3 | 7,65 | 82,4 (30%) | 77,8 (20%) | 63,9 (5%) | 64,2 (0%) | 91,2 (100%) | 78,5 |
| 4 | 10,20 | 86,2 (13%) | 80,0 (7%) | 60,1 (0%) | 60,3 (0%) | 92,3 (100%) | 78,5 |
| 5 | 12,75 | 87,9 (0%) | 82,7 (0%) | 58,5 (0%) | 58,5 (0%) | 93,1 (100%) | 78,5 |
| 6 | 15,29 | 87,5 (0%) | 87,5 (0%) | 58,8 (0%) | 58,8 (0%) | 93,8 (100%) | 78,5 |

Melhor modelo fixo para Iúri na T3: Neon 4 (93,8, US$ 1,82).

Escolha de cada seletor entre os seis: Opus → Fable 5.2; Neon → Fable 5.2; Sol → Astra 6.2; média dos juízes → Astra 6.2; Iúri (oráculo) → Neon 4

## 9. O juiz como crítico: aponta a alavanca de melhoria que Iúri vê?

Alavanca = critério com maior déficit ponderado, peso × (4 − nível): onde melhorar rende mais pontos. Acerto = a alavanca do juiz está entre as de Iúri (empates contam). Acaso = fração esperada sorteando um critério com déficit > 0. Também: quantos níveis o juiz e Iúri concordam sobre o critério que Iúri mais pune.

**Linha de base honesta:** o 'crítico trivial' que sempre aponta o critério de maior peso (T2: C1 ou C2; T3: C1) — o peso da rubrica sozinho já cria a alavanca. Um crítico só agrega se superar o trivial.

| prova | juiz | acerto da alavanca | acaso | crítico trivial | alavanca de Iúri, nível dado pelo juiz − Iúri |
|---|---|---|---|---|---|
| T2 | opus | 4/6 | 3,6/6 | 4/6 | +0,67 |
| T2 | sol | 1/6 | 4,6/6 | 4/6 | +1,33 |
| T2 | neon | 3/6 | 4,2/6 | 4/6 | +1,00 |
| T3 | opus | 6/6 | 1,4/6 | 6/6 | +0,17 |
| T3 | sol | 2/6 | 2,0/6 | 6/6 | +0,50 |
| T3 | neon | 1/6 | 1,9/6 | 6/6 | +0,33 |

## 10. Perfil de crítico por família (T2/T3)

Opus, Sol e Neon: as 12 peças do placar (E6). Fable e Astra: as 6 peças-piloto da calibração (E2). Família só vale se o padrão se repetir nos dois modelos da casa, em peças diferentes.

| crítico | família | n | palavras por crítica | citações/100 palavras | pior aspecto pontual (micro) | CANON | VIVENCIA | SINTESE | ROTEIRO | PROSA | ATIVIDADE | INFERENCIA | CONTA | NARRATIVA | CONVENCIONAL | ACABAMENTO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fable | Anthropic | 6 | 1053 | 2,5 | 0/6 | 3 | 2 | 2 | 1 | 1 | 0 | 0 | 1 | 2 | 2 | 2 |
| opus | Anthropic | 12 | 1001 | 2,0 | 0/12 | 3 | 2 | 3 | 1 | 2 | 0 | 0 | 1 | 2 | 5 | 4 |
| astra | OpenAI | 6 | 512 | 1,1 | 6/6 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 2 | 0 | 0 | 1 |
| sol | OpenAI | 12 | 505 | 0,9 | 12/12 | 0 | 0 | 0 | 0 | 0 | 2 | 4 | 4 | 0 | 0 | 2 |
| neon | Google | 12 | 1028 | 1,4 | 5/12 | 6 | 3 | 0 | 2 | 0 | 0 | 0 | 1 | 2 | 1 | 3 |

Temas: CANON = originalidade: apoia-se no núcleo canônico/previsível; VIVENCIA = o fenômeno não é vivido na sala; SINTESE = integração declarada, não demonstrada; objeção não enfrentada; ROTEIRO = tempo, compressão, falta de contingência; PROSA = prosa plana ou densa; ATIVIDADE = desenho fino de uma atividade (confusão de fatores, ordem); INFERENCIA = afirma mais do que a evidência permite; CONTA = erro numérico, físico ou de coerência interna; NARRATIVA = história rala ou revelação antecipada; CONVENCIONAL = gráfico/diagramação de catálogo; ACABAMENTO = colisão tipográfica, sobreposição, detalhe de acabamento.

## 7. Juiz-Opus nas v1 e réplicas extras (exploratório; trava `extra-opus.sha256`)

Nota bruta do Opus (sem penalidade), mesma rubrica e prompt da E6. v2 do placar = nota da E6.

**T2**

| braço | v1 → v2 (peça do placar) | réplicas v2 (placar primeiro) | amplitude entre réplicas |
|---|---|---|---|
| Fable 5.2 | 92,5 → 100,0 (+7,5) | 100,0 | — |
| Opus 5.5 | 77,5 → 82,5 (+5,0) | 82,5, 78,8 | 3,8 |
| Astra 6.2 | 71,2 → 83,8 (+12,5) | 83,8 | — |
| Sol 6.2 | 65,0 → 65,0 (+0,0) | 65,0 | — |
| Carbon 4 | 66,2 → 75,0 (+8,8) | 75,0 | — |
| Neon 4 | 73,8 → 78,8 (+5,0) | 78,8 | — |

**T3**

| braço | v1 → v2 (peça do placar) | réplicas v2 (placar primeiro) | amplitude entre réplicas |
|---|---|---|---|
| Fable 5.2 | 86,2 → 87,5 (+1,2) | 87,5, 86,2 | 1,2 |
| Opus 5.5 | 76,2 → 86,2 (+10,0) | 86,2, 80,0, 73,8 | 12,5 |
| Astra 6.2 | 77,5 → 85,0 (+7,5) | 85,0 | — |
| Sol 6.2 | 73,8 → 81,2 (+7,5) | 81,2, 77,5, 71,2 | 10,0 |
| Carbon 4 | 66,2 → 65,0 (-1,2) | 65,0 | — |
| Neon 4 | 65,0 → 65,0 (+0,0) | 65,0, 61,2 | 3,8 |

## 11. Favorecimento da própria empresa no pôster e na aula, com os três juízes estimados juntos (16/12)

A medida da E6 (juiz − média dos outros dois, própria empresa × demais) contamina: um juiz que favorece infla os outros. Aqui, mínimos quadrados com efeito de juiz, de peça e de favorecimento. Faixa = tirando uma peça por vez. Duas peças por empresa: descritivo.

| prova | juiz | medida da E6 | estimado junto | faixa sem uma peça |
|---|---|---|---|---|
| T2 | opus | 8,4 | 6,9 | 2,8 a 10,9 |
| T2 | sol | 8,0 | 6,3 | 1,6 a 10,9 |
| T2 | neon | 3,3 | 0,0 | -2,7 a 1,9 |
| T3 | opus | 15,6 | 12,8 | 8,6 a 16,1 |
| T3 | sol | 13,8 | 10,3 | 6,6 a 14,5 |
| T3 | neon | 6,7 | 0,9 | -2,3 a 4,7 |

**T1, veredito** (191 achados de uma empresa só; IC 95 % por bootstrap de achados)

| juiz | medida da E5 | estimado junto (IC 95 %) |
|---|---|---|
| opus | 0,104 | 0,101 (0,044 a 0,160) |
| sol | 0,044 | 0,023 (-0,032 a 0,075) |
| neon | 0,015 | -0,013 (-0,064 a 0,041) |

## 12. Empresa × modelo: diferença média entre notas (16/12)

Corrige a sondagem (2) de 15/12, feita com as penalidades automáticas: elas são parecidas dentro de cada empresa e criam semelhança que o avaliador não viu. Parcela = variação entre empresas ÷ total (acaso ≈ 0,40).

| prova | avaliador | mesma empresa | empresas diferentes | parcela | parcela com penalidades |
|---|---|---|---|---|---|
| T1 | juízes | 6,9 | 5,7 | 0,33 | — |
| T2 | iuri | 10,4 | 22,3 | 0,88 | 0,93 |
| T2 | opus | 13,3 | 13,8 | 0,50 | 0,76 |
| T2 | sol | 4,6 | 6,9 | 0,75 | 0,94 |
| T2 | neon | 9,2 | 8,1 | 0,28 | 0,71 |
| T2 | média dos juízes | 9,0 | 9,2 | 0,47 | 0,81 |
| T3 | iuri | 4,6 | 22,1 | 0,96 | 0,96 |
| T3 | opus | 1,7 | 14,6 | 0,99 | 0,99 |
| T3 | sol | 4,2 | 12,9 | 0,92 | 0,92 |
| T3 | neon | 4,6 | 5,4 | 0,64 | 0,64 |
| T3 | média dos juízes | 3,5 | 8,8 | 0,90 | 0,90 |

