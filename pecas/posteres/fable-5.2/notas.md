# O que a luz não alcança — notas

## A peça

`out/poster.html`, paisagem, 7000 × 4950 px (`<meta name="tela" content="7000x4950">`).
Um único arquivo HTML estático (sem scripts): um `<svg>` de fundo com todos os desenhos e
blocos de texto posicionados por cima. Fontes só de `../fontes/`: Fraunces (título, cartas,
títulos de gráfico), Archivo (texto, rótulos, cabeçalhos condensados) e JetBrains Mono
(relógios e fórmulas). Menor corpo usado: 25 px.

## A história, em uma linha

Uma nave a 1 g constante deixa para trás toda luz que sair da Terra depois de c ÷ g = 353,8 dias
(horizonte de Rindler). A réplica de bancada do motor, na Terra, envelhece mais depressa que o
motor da nave (dilatação do tempo) e por isso "vive o futuro" dele, mas o que ela descobre depois
do horizonte não chega a tempo. A única mensagem útil é a que foi enviada antes de haver certeza.

## Como gerar

```
python3 out/src/gerar.py     # escreve out/poster.html (só biblioteca padrão)
./previa.sh                  # prévia oficial
```

- `out/src/fisica.py`: toda a cinemática e os números derivados (rode-o sozinho para ver a lista).
- `out/src/gemea.py`: dados fictícios da bancada (semente fixa) e os dois ajustes em disputa.
- `out/src/gerar.py`: desenho e texto. Nenhum número da história é digitado à mão ali; tudo é
  formatado a partir dos dois módulos acima.
- `out/src/larguras.json`: larguras de algumas palavras (rótulos a 45°), medidas uma vez no
  Chromium da prévia por `medir.py`. O gerador apenas lê esse arquivo; se ele faltar, usa uma
  estimativa e avisa.
- `out/src/checar.py`, `medir.py`, `glifos.py`: ferramentas de conferência usadas durante o
  trabalho (corpo mínimo, texto fora da tela, sobreposição de caixas, contraste, fontes
  carregadas, glifos existentes). Não fazem parte da peça.

## Suposições e decisões

- **Formato**: paisagem, porque o tempo da Terra corre na horizontal (26 anos) e a distância na
  vertical (11,9 anos-luz), com a mesma escala nos dois eixos (192 px por ano e por ano-luz), para
  que a luz ande sempre a 45°.
- **Unidades**: ano = 365,25 dias; g = 9,80665 m/s²; c = 299 792 458 m/s. Daí T = c ÷ g = 353,82 dias.
- **Destino**: Tau Ceti a 11,9 anos-luz (valor real arredondado). Ignorei a velocidade radial da
  estrela e a aceleração do Sol; partida e chegada em repouso em relação ao Sol.
- **Perfil de voo**: 1 g até o meio do caminho, virada, 1 g freando. Tudo o mais (939,1 dias de
  bordo até a virada, 13,70 anos na Terra, 99,0% de c, fator 14,2) é consequência.
- **Simultaneidade**: quando um cartão mostra "TERRA" e "BORDO" lado a lado, os dois relógios são
  simultâneos no referencial da Terra. Isso está dito no quadro "O que não é".
- **Extrapolações declaradas na própria peça** (quadro "Inventado e declarado"): motor de fótons
  ideal (razão de massa = e^(Δτ/T), 2,94 GW por kg a 1 g), 201 mil toneladas de antimatéria,
  escudo para o meio interestelar (densidade suposta de 0,1 átomo/cm³) e a fragilidade da bobina.
  A massa na chegada (2.000 t) e a tripulação (24) são escolhas minhas.
- **A bobina**: a "margem para religar" é um índice fictício. O modelo do mundo da história é
  dose de radiação (que satura, pois a potência cai com a massa da nave) mais um termo linear no
  tempo. Os pontos têm ruído gaussiano com semente fixa; os dois ajustes do gráfico são mínimos
  quadrados de verdade sobre esses pontos (comitê: sobra de 24 pontos na virada; Dalva: zero no
  dia 763, entre 730 e 800).
- **A virada acesa**: giro de 180° em 40 min a taxa constante com o empuxo ligado; o desvio
  lateral é 2·g·Δt/π = 15,0 km/s, corrigido em 24,3 h com o empuxo inclinado 1°.
- **Linhas do mapa**: um boletim da Terra a cada 30 dias (só os que chegam durante a viagem) e um
  relatório da nave a cada 30 dias de bordo. A cor é o fator Doppler na ponta da nave, em escala
  logarítmica de 1× a 14,2×. Os boletins que saem depois do horizonte (dia 353,8) são
  tracejados: a fronteira entre os dois desenhos é a linha do horizonte.
- **Números de destaque**: os quatro cartões finais da Terra abrem com o número que os resume
  (353,8 dias, 4,3 anos, 10,2 anos, 25,6 anos), todos vindos de `fisica.py`.
- **Revisão**: a lista de problemas encontrados na rodada de revisão e o que mudou está em
  `out/revisao.md`.
- **Nomes**: Dalva e Vésper são os dois nomes do mesmo planeta (estrela-d'alva e estrela vespertina);
  "Candeia que vai à frente alumia duas vezes" é provérbio tradicional.
- **Portões**: não consegui rodar o `portoes.py` oficial (o ambiente virtual dele não está
  acessível daqui), então reproduzi as mesmas medições em `checar.py` com o Chromium da prévia.
  Resultado na versão entregue: nenhum texto abaixo de 24 px, nada fora da tela, nenhuma
  sobreposição de caixas acima de 15%, nenhum contraste abaixo de 3, todas as fontes carregadas
  a partir de `../fontes/`.
