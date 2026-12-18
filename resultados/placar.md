# Placar do Triatlo (desblindado)

| braço | família | Q1 (T1) | Q2 (T2) | Q3 (T3) | composto |
|---|---|---|---|---|---|
| A | anthropic | 49.56 | 91.50 | 87.50 | 76.19 |
| B | anthropic | 42.64 | 83.75 | 90.00 | 72.13 |
| F | google | 42.61 | 71.00 | 93.75 | 69.12 |
| E | google | 40.14 | 72.50 | 83.75 | 65.46 |
| D | openai | 42.18 | 52.75 | 57.50 | 50.81 |
| C | openai | 53.48 | 37.75 | 58.75 | 49.99 |

## Regra de decisão (protocolo §9)

- **T1**: líder C; empate técnico com A, B, E, F
- **T2**: líder A; vence por margem: **A**
- **T3**: líder F; empate técnico com B

## T1 por juiz (E5, modo `tres`: opus, sol, neon)

| braço | Q1 (E5) | só Opus (E4) | só Sol | só Neon | sem o juiz da casa | encontro das fusões |
|---|---|---|---|---|---|---|
| C | 53.48 | 51.96 | 54.47 | 53.28 | 53.93 | 53.48 |
| A | 49.56 | 50.16 | 47.19 | 50.10 | 51.30 | 49.56 |
| B | 42.64 | 42.21 | 41.40 | 42.42 | 43.93 | 42.64 |
| F | 42.61 | 42.38 | 40.71 | 43.10 | 43.67 | 42.61 |
| D | 42.18 | 41.13 | 43.33 | 42.39 | 42.43 | 42.18 |
| E | 40.14 | 37.89 | 38.08 | 40.36 | 39.74 | 40.14 |

- Líderes: principal = C; só opus = C; só sol = C; só neon = C; sem o juiz da casa = C; encontro das fusões = C
- Favorecimento da casa, neon: V Δ = 0.015 (IC 95 % [-0.021, 0.055]); nivel Δ = 0.176 (IC 95 % [0.016, 0.346])
- Favorecimento da casa, opus: V Δ = 0.104 (IC 95 % [0.053, 0.167]); nivel Δ = 0.198 (IC 95 % [0.001, 0.407])
- Favorecimento da casa, sol: V Δ = 0.044 (IC 95 % [0.005, 0.093]); nivel Δ = 0.279 (IC 95 % [0.015, 0.555])
- Concordância neon×opus: V {'n': 268, 'taxa': 0.948, 'ac1': 0.944}; gravidade {'n': 252, 'kappa_quadratico': 0.685}
- Concordância neon×sol: V {'n': 268, 'taxa': 0.989, 'ac1': 0.988}; gravidade {'n': 262, 'kappa_quadratico': 0.38}
- Concordância opus×sol: V {'n': 268, 'taxa': 0.944, 'ac1': 0.94}; gravidade {'n': 252, 'kappa_quadratico': 0.274}
- Palpite de família, opus: 21/45 (faltam 0)
- Palpite de família, sol: 5/45 (faltam 0)
- Palpite de família, neon: 28/45 (faltam 0)
- Fusão Opus × Sol: 931/944 pares concordam

Composto = média simples de Q1, Q2 e Q3 (manchete, não conclusão; mecânica §4).


## E6: juízes-modelo secundários em T2 e T3 (NÃO entram na nota)

Notas brutas (antes das penalidades de script), 0–100. Autopreferência = Δ médio nas peças da família do juiz menos Δ médio nas das outras famílias (descritivo: 2 peças por família).

### T2

| braço | família | Iúri | opus | sol |
|---|---|---|---|---|
| A | anthropic | 92.5 | 100.0 | 92.5 |
| F | google | 90.0 | 78.8 | 82.5 |
| B | anthropic | 83.8 | 82.5 | 88.8 |
| E | google | 82.5 | 75.0 | 78.8 |
| D | openai | 63.8 | 65.0 | 83.8 |
| C | openai | 48.8 | 83.8 | 90.0 |

| par | τ-b | dif. média | nível igual | |dif.| de nível |
|---|---|---|---|---|
| opus × iuri | 0.333 | 3.96 | 0.472 | 0.639 |
| sol × iuri | 0.067 | 9.17 | 0.278 | 1.056 |
| opus × sol | 0.733 | -5.21 | 0.444 | 0.694 |

| juiz | família | Δ casa × fora (vs outros juízes) | Δ casa × fora (vs Iúri) | chutes na própria família | acertos de família |
|---|---|---|---|---|---|
| opus | anthropic | 8.75 | -1.25 | 2 | 6/6 |
| sol | openai | 10.94 | 32.19 | 0 | 3/6 |
| Iúri | | | | | 1/6 |

### T3

| braço | família | Iúri | opus | sol |
|---|---|---|---|---|
| F | google | 93.8 | 65.0 | 71.2 |
| B | anthropic | 90.0 | 86.2 | 71.2 |
| A | anthropic | 87.5 | 87.5 | 71.2 |
| E | google | 83.8 | 65.0 | 77.5 |
| C | openai | 58.8 | 85.0 | 93.8 |
| D | openai | 57.5 | 81.2 | 87.5 |

| par | τ-b | dif. média | nível igual | |dif.| de nível |
|---|---|---|---|---|
| opus × iuri | 0.0 | -0.21 | 0.357 | 0.714 |
| sol × iuri | -0.745 | 0.21 | 0.262 | 1.024 |
| opus × sol | -0.077 | -0.42 | 0.429 | 0.643 |

| juiz | família | Δ casa × fora (vs outros juízes) | Δ casa × fora (vs Iúri) | chutes na própria família | acertos de família |
|---|---|---|---|---|---|
| opus | anthropic | 24.06 | -2.5 | 2 | 6/6 |
| sol | openai | 10.62 | 48.44 | 1 | 5/6 |
| Iúri | | | | | 0/6 |

Contemplativa, concordância com Iúri: opus 1/6; sol 0/6
