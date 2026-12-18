# Revisão — PUPILA (rodada única)

Olhei `out/previa.png` inteira e por partes, reli o enunciado e conferi os números com `out/src/fisica.py`.

## Problemas encontrados (do mais para o menos importante)

1. **A imagem-clímax (a Terra vista de Aracê) quase não se lê.** No quadro grande do cap. V, terra e oceano ficam num cinza escuro e as nuvens tomam conta. De longe, ninguém reconhece a América do Sul e a África, que são justamente a revelação da história.
2. **O arco fica aberto.** O subtítulo promete "Ia fotografar um planeta", mas o planeta de Aracê nunca aparece. A simetria do espelho (eles nos veem, nós os vemos) não se fecha visualmente.
3. **Rigor no herói.** O anel é legendado como visto em 19/01/2083, mas os valores do anel (1,608″) e do Sol (1,476″) foram calculados a 650 UA. Nessa data a sonda já estava a ~654 UA, então o desenho e as legendas não correspondem exatamente à data anunciada.
4. **Rótulos colidindo no gráfico do cap. II.** "548 UA, início do foco, 2078" e "650 UA, nov/2082" se sobrepõem no canto superior direito, em cima das linhas tracejadas.
5. **Rótulos cortados por linhas.** No diagrama da lente (cap. I), "sombra: nenhum raio se cruza aqui" e "linha focal →" são atravessados pelos raios. No diagrama do espaço-tempo (cap. VI), os nomes das diagonais encostam nas próprias diagonais.
6. **Detalhe de coerência.** A ficha da vela fala em "atraso de rádio", mas a comunicação da sonda é a laser. O certo é "atraso do sinal".
7. **Legibilidade das notas de rigor.** A linha final está em 24 px e cinza-escuro, no limite do mínimo. Subo para 26 px.

## Correções feitas

1. Novo tratamento tonal dos quadros da Terra (`terra.py`): continentes mais claros, desertos destacados, menos nuvens e curva de tons que abre as sombras. A costa do Brasil e a da África ficam legíveis, tanto no quadro grande quanto na tira de 8 quadros.
2. O cap. VI ganha a imagem da Pupila de Aracê b (32 × 32 pixels, ~450 km por pixel, 2086), ao lado do texto. O texto passa a dizer que a sonda mandou de volta o que vê deles. Assim fecha o arco "ia fotografar um planeta" e o espelho fica completo: 128 × 128 deles contra 32 × 32 nossos. A extrapolação está registrada em `notas.md`.
3. O anel do herói agora é calculado para a posição real da sonda em 19/01/2083 (~654 UA): raio do anel 1,603″, borda do Sol 1,468″, 1,09 raio solar. A legenda diz "a 654 UA".
4. Rótulo do foco reposicionado abaixo da curva, com halo, e rótulo dos 650 UA acima. Sem colisão.
5. Rótulos sobre linhas ganham halo da cor do fundo (`paint-order: stroke`) e os nomes das diagonais foram afastados.
6. "atraso de rádio" → "atraso do sinal".
7. Notas de rigor em 26 px, com um cinza mais claro.
