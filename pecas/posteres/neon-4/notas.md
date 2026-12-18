# Notas Técnicas e Físicas — *O Olho de 550 UA*

## 1. Premissa e Rigor Científico

Todos os valores numéricos apresentados no infográfico são calculados de forma integrada e verificada pelo módulo `out/src/physics.py` a partir das constantes físicas CODATA/IAU.

- **Sistema-alvo (fictício, fisicamente consistente):**
  - Estrela **HIP 118402** (anã laranja K2V): $M_\star = 0{,}76\,M_\odot$, $R_\star = 0{,}79\,R_\odot$, $L_\star = 0{,}34\,L_\odot$, temperatura efetiva $T_{\text{eff}} = 4.959\text{ K}$, raio de Schwarzschild $r_{s,\star} = 2.244{,}5\text{ m}$ e foco gravitacional mínimo $z_{0,\star} = R_\star^2 / (2 r_{s,\star}) = 449{,}80\text{ UA}$.
  - Planeta **Alba (HIP 118402 c)** a $d = 38{,}4\text{ anos-luz}$ ($11{,}77\text{ pc}$): semieixo maior $a = 0{,}58\text{ UA}$, período orbital $P = 185{,}1\text{ dias}$ (3ª lei de Kepler), fluxo incidente $1.376\text{ W/m}^2$ ($1{,}01\,S_\oplus$), $R_p = 1{,}12\,R_\oplus$ ($D = 14.271\text{ km}$), $M_p = 1{,}38\,M_\oplus$, gravidade superficial $10{,}80\text{ m/s}^2$ ($1{,}10\,g$) e densidade média $5{,}42\text{ g/cm}^3$.
- **Tecnoassinaturas espectrais (2091):**
  - Bandas de absorção no infravermelho médio de $\text{CF}_4$ ($\nu_3 = 7{,}79\,\mu\text{m}$, tempo de residência atmosférica $\sim 50.000\text{ anos}$) e $\text{SF}_6$ ($\nu_3 = 10{,}55\,\mu\text{m}$, $120\text{ ppt}$), moléculas com produção abiótica desprezível.
- **Astrodinâmica Sundiver (2098–2129):**
  - Assistência gravitacional retrógrada em Júpiter ($5{,}2\text{ UA}$) seguida de queda de $2{,}11\text{ anos}$ até periélio a $4{,}5\,R_\odot$ ($3{,}13\text{ milhões km}$), fluxo solar $3{,}11\text{ MW/m}^2$ ($2.283\,S_\oplus$), temperatura de equilíbrio do escudo térmico de carbono-carbono de $2.542\text{ K}$.
  - Combinação realista (baseada em estudos de velas solares Sundiver para a SGL): queima sólida Oberth ($\Delta v = 3{,}44\text{ km/s}$, $I_{\text{sp}} = 310\text{ s}$, razão de massa $3{,}1$) + vela de malha de carbono de $14.400\text{ m}^2$ ($120 \times 120\text{ m}$, massa com vela $240\text{ kg}$, número de leveza $\beta = 0{,}085$, temperatura da vela $1.653\text{ K}$), ejetada em $5\text{ UA}$, atingindo velocidade hiperbólica final $v_\infty = 94{,}05\text{ km/s}$ ($19{,}84\text{ UA/ano}$) e chegando a $550\text{ UA}$ em $27{,}7\text{ anos}$ após o periélio.
- **Óptica da Lente Gravitacional Solar:**
  - Deflexão na fotosfera $\alpha(R_\odot) = 4 G M_\odot / (c^2 R_\odot) = 1{,}751''$; foco mínimo $z_0 = 547{,}74\text{ UA}$.
  - Ganho ondulatório de pico em $550\text{ nm}$: $G_{\text{pico}} = 4\pi^2 r_s / \lambda = 2{,}12 \times 10^{11}$; ganho fotométrico médio sobre abertura de $1{,}2\text{ m}$: $\sim 7{,}8 \times 10^8$ a $610\text{ UA}$.
  - Diâmetro da imagem projetada $D_{\text{img}} = D_{\text{Alba}}(z/d)$: de $3{,}32\text{ km}$ ($565\text{ UA}$) a $4{,}18\text{ km}$ ($712\text{ UA}$).
  - Função de espalhamento de ponto (PSF) calculada numericamente com a função de Bessel real $J_0^2(u)$.
- **Ponte Óptica de Lente Dupla e Extrapolações Explícitas:**
  - Comprimento de onda universal sem unidades humanas: $\lambda_{\text{ponte}} = \lambda_{\text{HI}} / 2^{17} = 1.610{,}27\text{ nm}$ (janela de infravermelho próximo com baixa extinção interestelar e menor brilho coronal).
  - Extrapolação explícita de engenharia do século XXII: supressão coronográfica de $10^{-6}$ em $b = 1{,}02\text{–}1{,}14\,R_\odot$, deconvolução coordenada por nove sondas em formação, manutenção de posição lateral na linha cáustica com precisão métrica e atenuação conservadora do ganho de transmissão estelar ($G_{\text{tx,ef}} = 10^4$, várias ordens de grandeza abaixo do limite ideal de vácuo) devido à dispersão no plasma coronal da estrela K2V. Com laser transmissor de $1{,}0\text{ W}$ ($D_{\text{tx}} = 1{,}0\text{ m}$) em $450\text{ UA}$ atrás de HIP 118402 e receptor $1{,}2\text{ m}$ em $712\text{ UA}$, obtém-se $5{,}46\text{ pW}$ ($4{,}43 \times 10^7\text{ fótons/s}$), permitindo decodificação de $64{,}0\text{ kbit/s}$ ($13{,}54\text{ GB}$ em $19\text{ dias e } 14\text{ horas}$).
- **Decaimento do RTG de Pu-238:**
  - Meia-vida de $87{,}7\text{ anos}$ somada a degradação termoelétrica de $1{,}4\%\text{/ano}$: de $220\text{ W}_e$ (2098) para $109\text{ W}_e$ (2129) e $91\text{ W}_e$ (2138).

## 2. Decisões Técnicas e de Design

- **Formato:** `out/poster.html` autocontido em proporção A0 retrato (`4950 × 7000 px`), declarado via `<meta name="tela" content="4950x7000">`.
- **Geração 100% programática:** todo o HTML, CSS, diagramas SVG e as quatro renderizações planetárias 3D (projeção ortográfica esférica consistente com terreno procedural, oceanos, nuvens, iluminamento solar K2V, degradação de deconvolução e mapa cartométrico de alta resolução da Planície de Basalto) são gerados exclusivamente em Python 3 biblioteca padrão (`math`, `random`, `struct`, `zlib`, `base64`) pelos scripts em `out/src/`.
- **Tipografia:** quatro famílias locais de `fontes/` (`Fraunces`, `Source Serif 4`, `Archivo`, `IBM Plex Mono`), referenciadas via `../fontes/...`, com corpo mínimo rigorosamente $\ge 24\text{ px}$ em toda a peça.
