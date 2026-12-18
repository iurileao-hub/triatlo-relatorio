# Análises pós-chave (pré-especificadas em 12/12; script de 14/12)

## AV1 §3, T2: âncora e contexto

- Âncora (bruta): t2-C-r3 48.75 × média G 60.62 → -11.88; (final): -22.9
- Contexto (final_Q2): Δ AV1 +11.25 · ordem ABEFDC · 1º−6º 53.75 · vizinhos [7.75, 11.25, 1.5, 18.25, 15.0] (3 menores que |Δ|) · famílias {"anthropic": 87.62, "google": 71.75, "openai": 45.25} (1ª−3ª 42.38)
- Contexto (bruta): Δ AV1 +11.25 · ordem AFBEDC · 1º−6º 43.75 · vizinhos [2.5, 6.25, 1.25, 18.75, 15.0] (3 menores que |Δ|) · famílias {"anthropic": 88.12, "google": 86.25, "openai": 56.25} (1ª−3ª 31.88)

## (a) Halo

- t2: 10 peças; r médio 0.449; 1º componente 0.561 (fator global: False); constantes []
- t3: 6 peças; r médio 0.826; 1º componente 0.858 (fator global: True); constantes []
- t3r_fable: 8 peças; r médio None; 1º componente None (fator global: None); constantes ['k1', 'k2', 'k3', 'k5']

## (b) Preferência × nota (AV1 T2)

- concorda 2/2; empate de nota 0; [{"par": ["AVUR", "M3CU"], "preferida": "M3CU", "dif_nota_preferida_menos_outra": 6.25}, {"par": ["T43A", "UTUD"], "preferida": "T43A", "dif_nota_preferida_menos_outra": 16.25}]

## (c) Opus × Iúri

- Spearman t2 (10 peças): média 0.131; {"C1": 0.505, "C2": 0.625, "C3": 0.385, "C4": 0.0, "C5": -0.111, "C6": -0.616}
- Spearman t3 (6 peças): média -0.212; {"C1": 0.0, "C2": -0.66, "C3": -0.5, "C4": -0.25, "C5": 0.112, "C6": 0.316, "C7": -0.5}
- pares triatlo_t2: {"todos": {"n": 15, "concorda": 10, "discorda": 5, "empate": 0, "frac_concorda": 0.667}, "com_anthropic": {"n": 9, "concorda": 7, "discorda": 2, "empate": 0, "frac_concorda": 0.778}, "sem_anthropic": {"n": 6, "concorda": 3, "discorda": 3, "empate": 0, "frac_concorda": 0.5}, "discordancias_uma_anthropic": {"opus_pos_anthropic_acima": 1, "opus_pos_anthropic_abaixo": 1}}
- pares triatlo_t3: {"todos": {"n": 15, "concorda": 7, "discorda": 7, "empate": 1, "frac_concorda": 0.5}, "com_anthropic": {"n": 9, "concorda": 6, "discorda": 3, "empate": 0, "frac_concorda": 0.667}, "sem_anthropic": {"n": 6, "concorda": 1, "discorda": 4, "empate": 1, "frac_concorda": 0.2}, "discordancias_uma_anthropic": {"opus_pos_anthropic_acima": 2, "opus_pos_anthropic_abaixo": 0}}
- pares av1_t2: {"todos": {"n": 6, "concorda": 5, "discorda": 1, "empate": 0, "frac_concorda": 0.833}, "com_anthropic": {"n": 0, "concorda": 0, "discorda": 0, "empate": 0, "frac_concorda": null}, "sem_anthropic": {"n": 6, "concorda": 5, "discorda": 1, "empate": 0, "frac_concorda": 0.833}, "discordancias_uma_anthropic": {"opus_pos_anthropic_acima": 0, "opus_pos_anthropic_abaixo": 0}}

## Tese

- H1 t2: formados 1/3, rótulo certo 0/3 → não sustenta; {"anthropic": {"palpites": ["anthropic", "openai"], "formado": false, "rotulo_certo": false}, "google": {"palpites": ["anthropic", "openai"], "formado": false, "rotulo_certo": false}, "openai": {"palpites": ["google", "google"], "formado": true, "rotulo_certo": false}}
- H1 t3: formados 3/3, rótulo certo 0/3 → sustenta; {"anthropic": {"palpites": ["openai", "openai"], "formado": true, "rotulo_certo": false}, "google": {"palpites": ["anthropic", "anthropic"], "formado": true, "rotulo_certo": false}, "openai": {"palpites": ["google", "google"], "formado": true, "rotulo_certo": false}}
- **H1: NÃO SUSTENTA** (≥ 2/3 em cada prova)
- H2 (Iúri) t2: irmãs 10.42 × outras 22.29
- H2 (Iúri) t3: irmãs 4.58 × outras 22.08
- **H2 (Iúri): SUSTENTA**
- T2' (Opus) t2: irmãs 13.33 × outras 13.75
- T2' (Opus) t3: irmãs 1.67 × outras 14.58
- **T2' (Opus): SUSTENTA**
- H3 (Iúri; a T3 caiu, D-AV1-1/2): 1/2 casos ≤ 5 → regra '≥ 3 de 4': False; {"t2": {"6.2": {"notas": [58.75, 62.5], "amplitude": 3.75, "ate_5": true}, "6.3": {"notas": [65.0, 78.75], "amplitude": 13.75, "ate_5": false}}}
- T4' (Opus): 3/4 casos ≤ 5 → regra '≥ 3 de 4': True; {"t2": {"6.2": {"notas": [80.0, 78.75], "amplitude": 1.25, "ate_5": true}, "6.3": {"notas": [83.75, 90.0], "amplitude": 6.25, "ate_5": false}}, "t3": {"6.2": {"notas": [81.25, 85.0], "amplitude": 3.75, "ate_5": true}, "6.3": {"notas": [85.0, 85.0], "amplitude": 0.0, "ate_5": true}}}
- T5': W = 0.286 (2 repos × 6 braços; fora: ['repo-pequeno']) → específico de caso (< 0,4)
