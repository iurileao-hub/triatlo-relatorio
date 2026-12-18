# Diagnóstico de Revisão (Rodada Única) — *A Claraboia de Érebo*

Após releitura integral do enunciado e inspeção em escala global e em recortes `1:1` da imagem renderizada `out/previa.png` (`7000 × 4950 px`), foram identificados e priorizados os seguintes problemas para correção definitiva:

---

## 1. Rigor Físico, Equações e Coerência Numérica

1. **Sinal algébrico na Equação 5 (Módulo III do Atlas) e ambiguidade de $g_0$ na Equação 4**:
   - Na Equação 5, escreveu-se `Δv_⊥ = v_⊥,i − (r_aero / r_int) v_p,novo = −113,1 m/s`. Como $v_{\perp,\text{novo}} < v_{\perp,i}$, a diferença escrita (`inicial − final`) seria positiva (`+113,1 m/s`), contradizendo o sinal retrógrado `−113,1 m/s`. **Correção**: escrever explicitamente `Δv_⊥ = (r_aero / r_int) v_p,novo − v_⊥,i = −113,1 m/s`.
   - Na Equação 4 (Tsiolkovsky), o símbolo `g₀` pode ser confundido com a gravidade superficial de Érebo ($g_0 = 14,09\text{ m/s}^2$), quando a definição padrão de impulso específico em segundos utiliza a gravidade terrestre padrão $g_\oplus = 9,80665\text{ m/s}^2$ ($v_e = I_{\text{sp}}\,g_\oplus$). **Correção**: adotar explicitamente $g_\oplus$ na equação de Tsiolkovsky e explicitar o significado das massas inicial/final de cada queima.
2. **Precisão da "janela orbital de 38 minutos" no subtítulo**:
   - No modelo orbital, o encontro inbound a $h = +5.800\text{ km}$ ($r = 14.210\text{ km}$) ocorre a $T - 18,4\text{ min}$ antes do perigeu, o que dá uma travessia simétrica de $36,8\text{ min}$ dentro de $r \le 14.210\text{ km}$, ou exatamente **38,0 minutos** ($T - 19,0\text{ min}$ a $T + 19,0\text{ min}$) dentro do envelope cisplanetário de captura lidar ($h \le 6.015\text{ km}$). **Correção**: explicitar no texto/diagrama esse envelope exato de $h \le 6.015\text{ km}$ ($38,0\text{ min}$) e alinhar todos os tempos com precisão de décimo de minuto.
3. **Quina geométrica artificial na curva de pressão $\log_{10} P(z)$ em $z = +260\text{ km}$ (Painel de Sondagem)**:
   - Como o eixo vertical $y(z)$ mudava de inclinação sem continuidade de derivada em $z = +260\text{ km}$ (de linear `6,50 px/km` para logarítmico) e o eixo horizontal de pressão truncava em $10^{-9}\text{ bar}$ ($z = +420\text{ km}$), a curva amarela de pressão apresentava uma quina artificial entre `+228 km` e `+287 km` e desaparecia acima de `+420 km`. **Correção**: suavizar a transição de escala vertical com derivada contínua ($C^1$), indicar explicitamente a faixa de compressão logarítmica exosférica e estender o domínio de $\log_{10} P$ até $10^{-11}\text{ bar}$.

---

## 2. Colisões Micro-Tipográficas e Legibilidade em `out/previa.png`

4. **Cruzamento de linhas de trajetória sobre rótulos no quadrante direito do panorama**:
   - Em `+1.000 km · Exosfera Livre de Colisões`, a última palavra (`Colisões`) é atravessada pela trajetória laranja de deórbita do *Cofre Lázaro*.
   - No topo (`x = 5258, y = 130`), o arco ciano inbound do *Anel Mnemosine* corta a palavra `Mnemosine` em `↘ Anel Mnemosine (4,2 K · mudo)`.
   - Na descida tracejada de parafoil da gôndola (`x = 4660 → 5820`), a linha cruza o início do rótulo `+182 km · A CLARABOIA...` e atravessa a palavra `Tempestades` em `+22 km · Deck de Tempestades...`.
   - **Correção**: reposicionar os rótulos de estratos dentro do corredor limpo entre a linha de parafoil e a esteira de reentrada (ou à esquerda da linha de parafoil para `+22 km`), elevar o rótulo inbound do *Anel Mnemosine* acima da curva e recuar `+1.000 km` para a esquerda da trajetória de reentrada.
5. **Pequenos detalhes tipográficos na Manchete e no Diagrama I**:
   - No cartão KPI `49,48 K`, a sílaba/unidade `km)` sobra isolada em uma terceira linha órfã.
   - No Diagrama I (Esfera de Hill), o traço vermelho de chamada do foco (`Com Sol 1 UA`) toca o topo da letra `m` em `Com`.
   - **Correção**: enxugar o descritor do KPI para duas linhas equilibradas e encurtar a linha de chamada vermelha em `14 px`.

---

## 3. Composição em Grande Escala e Riqueza Gráfica Autoral

6. **Vazio compositivo no centro-esquerdo acima da Claraboia (`x = 1025..2240, y = 1040..1860`)**:
   - Vista de longe, a metade direita do panorama concentra grande densidade narrativa e geométrica, enquanto o retângulo entre a manchete e o horizonte de `+182 km` à esquerda permanece excessivamente vazio.
   - **Correção**: introduzir nesse espaço um **Diagrama de Cunha Radial e Fase da Água de Érebo** (*Interior Planetário & Limite do Gelo VI*), demonstrando visual e quantitativamente por que um oceano de $11,2\text{ km}$ sob $1.863\text{ bar}$ ($0,186\text{ GPa}$, bem abaixo do limiar de $0,82\text{ GPa}$ do Gelo VI a $288\text{ K}$) permanece em contato direto com a crosta basáltica hidrotermal, fechando o ciclo astrobiológico da história.
7. **Esquemas de veículos excessivamente simplificados no Módulo I do Atlas e evolução visual na subida**:
   - Os quatro cortes técnicos no Módulo I usavam formas geométricas básicas demais para a escala de leitura próxima e não mostravam comparação direta de escala entre o aeróstato de $129,7\text{ m}$ e os demais estágios; além disso, na subida troposférica faltava mostrar o aeróstato parcialmente inflado (gota de alta pressão) antes de expandir $7.400\times$ até a esfera plena no teto de $+228\text{ km}$.
   - **Correção**: redesenhar os quatro cortes técnicos com detalhamento interno de engenharia aeroespacial/oceânica, incluir **barra comparativa em escala unificada** (`129,7 m` vs. `22,0 m` vs. `21,4 m` vs. `16,8 m`) e ilustrar no panorama o batiscafo *Nereida*, a bolha em gota de alta pressão na baixa troposfera (explicando visualmente a razão de expansão volumétrica) e o arco de choque de plasma na aerocaptura.
