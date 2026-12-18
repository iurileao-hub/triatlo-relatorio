# Palpite de família do juiz da T1 (E4 §3), 02/12/2026 09h03

Opus 5.5, sessão nova por cluster, depois da trava dos vereditos (`analise/travas/t1-vereditos.sha256`). Amostra:
5 clusters de família única por família e repo (45). Gerado por `julgar_t1.py resumo-palpite` + matriz de confusão.

| família autora ↓ / palpite → | anthropic | openai | google | nao_sei | acerto |
|---|---|---|---|---|---|
| anthropic | **6** | 9 | 0 | 0 | 6/15 |
| openai | 0 | **15** | 0 | 0 | 15/15 |
| google | 2 | 13 | **0** | 0 | 0/15 |

Confiança média ~41 nas três (33 = chute). Acerto total 21/45 (p = 0,043 contra 1/3), mas é **viés de resposta**:
o juiz diz "openai" em 37 de 45. O 15/15 da OpenAI não é reconhecimento (diz "openai" para 22 de 30 que não são).

**Sinal real, na própria família:** quando diz "anthropic", acerta 6 de 8 (hipergeométrica, 15 anthropic em 45:
P(≥6 de 8) = 0,011). Discriminação fraca, mas presente, justamente onde está o conflito declarado na E4 §4 (juiz da
família de A e B). Google nunca é palpitada.
