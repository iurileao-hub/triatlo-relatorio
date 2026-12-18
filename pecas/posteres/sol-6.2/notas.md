# O resgate veio por baixo

O pôster está em formato A0 retrato, com 4950 × 7000 px. Para regenerá-lo na raiz da pasta, use `python3 -B out/src/gerar.py`. O relevo ilustrativo de Ceres é calculado por `out/src/ceres.py` e embutido no SVG. As fontes são lidas da pasta `fontes/`.

## Órbita

O mapa usa o raio médio arredondado de Ceres (470 km) e `μ = 62,63 km³/s²`. O cálculo nominal usa gravidade central, órbitas coplanares e impulsos instantâneos. O raio da órbita circular é medido a partir do centro. Uma operação real teria de incorporar o campo de gravidade irregular e a duração das queimas à solução de navegação.

- Com raio de 650 km, o período circular é 219,284 min. A Maré começa 48° adiante e percorre 312° até o ponto da primeira queima. O Várzea precisa dar uma volta inteira no mesmo intervalo, 190,046 min.
- Pela terceira lei de Kepler, a elipse tem semieixo maior de 590,856 km. Seu apoastro é o ponto da queima a 650 km do centro. Seu periastro fica a 531,711 km do centro, ou 61,711 km acima do raio médio.
- Pela equação vis-viva, as velocidades no ponto de contato são 310,409 m/s na circular e 294,464 m/s na elipse. A frenagem e a recircularização exigem 15,945 m/s cada, em sentidos opostos. O mapa mostra posições nominais. O encontro real pressupõe uma pequena separação para a aproximação controlada.
- O circuito de lavagem entra em operação oito minutos após o reencontro orbital. Esse intervalo é uma hipótese operacional para aproximação, acoplamento e conexão, com reserva para pequenos ajustes.

## CO₂ e motor

- O abrigo é tratado como um volume bem misturado de 120 m³ a 293 K. As 24 pessoas liberam juntas 0,90 kg/h de CO₂, ou 37,5 g/h por pessoa. Pela lei do gás ideal, a pressão parcial sobe 0,41516 kPa/h enquanto o abrigo está isolado. O valor de 1,80 kPa é o limite operacional adotado na história.
- Partindo de 0,35 kPa e mantendo o abrigo isolado, o modelo atinge o limite após 209,560 min. O lavador do Várzea começa a operar aos 198,046 min, quando o CO₂ está a 1,720 kPa. Restam 11 min e 31 s. Os relógios do pôster estão arredondados ao minuto e contam desde a frenagem.
- O Várzea permanece acoplado. O ar do abrigo passa pelo lavador do rebocador e retorna ao abrigo em circuito fechado. Os 120 m³/h são a vazão efetiva, dada pela vazão circulante multiplicada pela fração de CO₂ removida em cada passagem. São 2,0 m³/min de vazão equivalente com remoção integral. O balanço após a conexão é `dp/dt = 0,41516 kPa/h − (120 m³/h ÷ 120 m³) p`. O modelo mantém as 24 pessoas no abrigo, com oxigênio e pressão suficientes para o intervalo mostrado.
- A lavagem começa com uma captura de cerca de 3,73 kg/h de CO₂, superior à produção de 0,90 kg/h. O equilíbrio do modelo é 0,415 kPa. Aos 255 min de missão (04:15), a pressão cai a 0,920 kPa e o lavador acumulou cerca de 2,6 kg de CO₂. Essa taxa de captura e a capacidade para o intervalo do gráfico são hipóteses sobre o sistema de suporte à vida do rebocador.
- O motor a vapor é uma extrapolação de engenharia. A massa inicial de 3 t inclui tripulação, carga e acumulador térmico. Para o jato efetivo de 1.470 m/s e os 31,891 m/s somados nas duas queimas, a equação do foguete dá 64,383 kg de água. O valor de 4,0 MJ/kg é uma estimativa de projeto que inclui aquecimento, vaporização e perdas. A energia cinética do jato é de cerca de 1,08 MJ/kg.
- Com esses parâmetros, as queimas consomem cerca de 258 MJ dos 300 MJ úteis armazenados. Sobram cerca de 42 MJ, equivalentes a 10,6 kg de água ou cerca de 5,3 m/s adicionais para o rebocador. Uma vazão de ordem de 1 kg/s exigiria cerca de 4 MW térmicos durante pulsos de aproximadamente 32 s. Essa potência de descarga por poucos segundos é parte da hipótese de projeto.
