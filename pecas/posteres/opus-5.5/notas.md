# PUPILA — notas de autoria e de rigor

## A peça
- Entrega: `out/poster.html` (retrato, 4950 × 7000 px, declarado em `<meta name="tela">`).
- Gerada por `out/src/gerar.py` (Python 3, só biblioteca padrão):
  - `fisica.py` calcula **todos** os números do texto e dos gráficos (rode `python3 fisica.py` para ver o quadro);
  - `terra.py` desenha os quadros da Terra "vistos de Aracê" (continentes em polígonos feitos à mão, nuvens em ruído determinístico, iluminação calculada com uma efeméride solar simples) e não usa nenhuma imagem externa;
  - `png.py` escreve os PNGs embutidos (data URI); `cmap.py` confere se cada fonte tem os glifos usados.
- Fontes (todas de `fontes/`): Fraunces (voz: título, capítulos, citações), Source Serif 4 (narrativa), JetBrains Mono (dados, registros, equações; tem grego e sobrescritos), Archivo condensada (rótulos).
- Cor: fundo quase preto; **dourado = luz natural** (Sol, Aracê, luz da Terra); **vermelho = o sinal deles** (H-alfa, 656 nm); branco = o que é nosso.

## A história (premissa)
A sonda Pupila vai à linha focal gravitacional do Sol (≥ 548 UA), oposta à estrela fictícia Aracê (17,0 anos-luz), para fotografar o planeta Aracê b. Ao calibrar na estrela, detecta um laser em H-alfa que só pode vir de um transmissor posto na linha focal de Aracê — duas lentes estelares em série. O sinal carrega quadros da Terra, captados pela "retina" deles; pela ida e volta da luz (2 × 17 anos + 13 dias), mostram a Terra de 34 anos antes — incluindo o dia do lançamento. A sonda responde com um eco em 2084; a resposta mais cedo possível chega em 2118.

## Física usada (fórmulas)
- Deflexão: α = 4GM/(c²b); foco: z = b²c²/(4GM) → 547,8 UA no limbo.
- Ganho no eixo para fonte pontual: μ₀ = 4π²r_s/λ (r_s = 2GM/c²); PSF ∝ J₀²(kθρ), 1º zero a 3,2 cm a 650 UA em 656 nm.
- Ganho médio num espelho de raio a (a ≫ escala da PSF): 2b/a → área efetiva 2π·a·b (um anel de raio b e largura a). Fora do eixo, a uma distância ρ ≫ a: ganho ≈ b/ρ (daí a "cúspide" 1/ρ).
- Enlace com duas lentes: Pr = Pt · A_A · A_S / (λd)², com A = 2π·a·b em cada ponta.
- Fonte estendida (Aracê) vista do centro da sua imagem: ganho médio 2b/R_img.
- Vela: carga crítica 1,53 g/m² para β = 1 (refletor ideal); queda de 1 UA para periélio 0,1 UA; no periélio a vela fica de frente para o Sol e a trajetória vira hipérbole com μ efetivo = GM(1−β).
- Temperatura da vela: equilíbrio com absortância 0,08 e emissividades 0,05 (frente) + 0,60 (verso).

## Suposições e extrapolações (declaradas)
- Aracê: 0,80 massa solar, 0,75 raio solar, 0,35 luminosidade solar (Tef ≈ 5.130 K), aproxima-se do Sol a 12 km/s. Aracê b: a 0,59 UA (mesma insolação da Terra), 1,12 raio terrestre. Tudo fictício.
- Coordenadas de Aracê (AR 20h33m, DEC −20°) escolhidas para que ela culmine sobre Alcântara no instante do lançamento (14/03/2049, 12h UTC); a sonda vai na direção oposta.
- Vela com carga de 2,55 g/m² (β = 0,6): extrapolação; as velas atuais têm ~10 g/m².
- Lentes ideais: sem a turbulência e o brilho da coroa solar, sem erro de apontamento. Na prática a coroa é o ruído dominante; a peça cita isso, mas não o modela.
- Espelho de 1 m nas duas pontas; transmissor deles a 800 UA de Aracê (qualquer ponto além de 385 UA serviria). Com isso, 1,7 × 10¹² fótons/s medidos implicam ≈ 1 mW.
- Perfil da linha H-alfa de Aracê: núcleo com intensidade residual 0,30 (forma lorentziana, meia-largura 0,04 nm); canal espectral de 0,002 nm.
- O anel do herói é calculado para a posição real da sonda em 19/01/2083 (~654 UA: anel de 1,603″, Sol de 1,468″). Os demais valores da lente (ganho, área, enlace) são calculados a 650 UA. A sonda segue a 20 UA/ano: estava a ~654 UA no clarão (19/01/2083) e ~678 UA no eco (abril/2084); isso muda esses valores em menos de 2 % e não altera nenhuma conclusão.
- Atrasos: luz Terra → retina deles e de volta = 2 × 17,0 anos + (2 × 800 + 650) UA/c ≈ 34 anos e 13 dias. O quadro do lançamento chega em 27/03/2083.
- Voyager 1: 173 UA em nov/2026 (1 dia-luz), 3,57 UA/ano; a Pupila passa por essa distância em 2066 (direções diferentes no céu; é comparação de distância ao Sol).
- Os quadros da Terra são ilustrações: continentes aproximados, nuvens sintéticas; a geometria (lado iluminado, fase de ~49°, polo sul inclinado para o observador) segue as posições calculadas.
- Imagem de Aracê b (cap. VI): 32 × 32 pixels, ~450 km por pixel, obtida em 2086. Exige que a Pupila se desloque ~53.500 km lateralmente até a imagem do planeta e a acompanhe a ~21 m/s (propulsão elétrica de baixo empuxo, extrapolação). A superfície é procedural.
- Personagens (Helena Duarte, Tomás Arakaki) são fictícios.
