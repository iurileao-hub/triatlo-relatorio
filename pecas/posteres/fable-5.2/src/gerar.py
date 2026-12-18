#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera out/poster.html — "O que a luz não alcança".

Uso:  python3 out/src/gerar.py
Só biblioteca padrão. Todos os números do pôster vêm de fisica.py e gemea.py;
nenhum valor numérico da história é digitado à mão neste arquivo.
"""
import math, os, html as _html
import fisica as F
import gemea as GM

W, H = 7000, 4950
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "..", "poster.html")

# ----------------------------------------------------------------- paleta
BG = "#0a0c12"
BG2 = "#10141e"
PAPEL = "#f4eddc"
TXT = "#dcd5c5"
TXT2 = "#a9a395"
FIO = "#3b4252"
FIO2 = "#252a36"
AMBAR = "#ffb52e"
AMBAR_HI = "#ffe9ad"
AZUL = "#7db9ff"
AZUL_HI = "#dcebff"
VERM = "#ff5a44"
OURO = "#d9b46a"

RAMPA = [(0.0, (255, 244, 214)), (0.38, (255, 200, 84)), (0.72, (255, 128, 52)), (1.0, (224, 44, 44))]

def cor_doppler(k):
    u = max(0.0, min(1.0, math.log(k) / math.log(F.K_MAX)))
    for (u0, c0), (u1, c1) in zip(RAMPA, RAMPA[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0)
            return "#%02x%02x%02x" % tuple(round(a + (b - a) * f) for a, b in zip(c0, c1))
    return "#%02x%02x%02x" % RAMPA[-1][1]

# ----------------------------------------------------------------- utilidades
def nb(x, d=0):
    """Número no formato brasileiro: 1.234,5"""
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")

def e(s_):
    return _html.escape(s_, quote=False)

# larguras de texto medidas no Chromium por medir.py (cache; o gerador só lê o JSON)
import json
_LARG_ARQ = os.path.join(AQUI, "larguras.json")
LARG = json.load(open(_LARG_ARQ, encoding="utf-8")) if os.path.exists(_LARG_ARQ) else {}
PEDIDOS = []
def larg(texto, cls, corpo):
    k = cls + "|" + texto
    if k in LARG:
        return LARG[k]
    PEDIDOS.append([cls, texto])
    return len(texto) * corpo * 0.5

SVG = []      # camadas do desenho (um único <svg> de fundo)
BLOCOS = []   # blocos de texto em HTML
RETS = []     # retângulos ocupados por texto (a malha de cruzes não passa por baixo)

def s(x):
    SVG.append(x)

def tx(x, y, t, cls, anc="start", rot=None, extra=""):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    s(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anc}"{tr}{extra}>{e(t)}</text>')

def bloco(x, y, w, h, conteudo, cls=""):
    RETS.append((x - 30, y - 30, x + w + 30, y + h + 30))
    BLOCOS.append(f'<div class="blk {cls}" data-h="{h}" style="left:{x}px;top:{y}px;width:{w}px">{conteudo}</div>')

def reserva(x0, y0, x1, y1):
    RETS.append((x0, y0, x1, y1))

def selo_svg(x, y, n, lado, r=30):
    cor = AZUL if lado == "t" else AMBAR
    s(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{cor}" stroke="{BG}" stroke-width="5"/>')
    if r > 32:
        s(f'<text x="{x:.1f}" y="{y + 13.5:.1f}" class="selog" text-anchor="middle">{n}</text>')
    else:
        s(f'<text x="{x:.1f}" y="{y + 11.5:.1f}" class="selo" text-anchor="middle">{n}</text>')
RM = 36   # raio dos selos no mapa

def linha(x0, y0, x1, y1, cor, lw=2, dash=None, op=None, cap="butt"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' stroke-opacity="{op}"' if op is not None else ""
    s(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{cor}" stroke-width="{lw}"{d}{o} stroke-linecap="{cap}"/>')

def anel(x, y, r, cor, lw=5):
    s(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{BG}" stroke="{cor}" stroke-width="{lw}"/>')

# ----------------------------------------------------------------- geometria do mapa
X0, ESC = 430, 192                     # origem; px por ano (e por ano-luz): a luz anda a 45°
YE = 3035                              # linha da Terra
YTC = YE - F.D * ESC                   # linha de Tau Ceti
T_FIM = 26.95                          # até onde vai o eixo do tempo

def X(t): return X0 + ESC * t
def Y(d): return YE - ESC * d
def P(tau):
    t, x = F.nave(tau)
    return X(t), Y(x)

def x_curva(ypix):
    """x (px) da linha de mundo da nave na altura ypix (para conferir folgas do layout)."""
    d = (YE - ypix) / ESC
    if d <= F.X1:
        return X(F.T * math.sinh(math.acosh(1 + d / F.T)))
    return X(F.T_CHEG - F.T * math.sinh(math.acosh(1 + max(0.0, F.D - d) / F.T)))

def folga(nome, x_dir, y_base, minimo=95):
    f_ = x_curva(y_base) - x_dir
    if f_ < minimo:
        print(f"  AVISO folga pequena até a curva: {nome}: {f_:.0f}px")

DIA = 1 / F.ANO_D

# ================================================================= FUNDO
s(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
s(f'<rect width="{W}" height="{H}" fill="url(#gFundo)"/>')

# ================================================================= MAPA: pipa (região causal da viagem)
pts = [P(F.TAU_CHEG * i / 320) for i in range(321)]
pipa = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{X(F.VE_CHEGADA):.1f},{YE} Z"
s(f'<path d="{pipa}" fill="url(#gPipa)"/>')

# ================================================================= MAPA: sinais periódicos
s('<g stroke-linecap="butt" fill="none">')
for te_d in range(30, int(F.U_CHEG * F.ANO_D) + 1, 30):          # boletins da Terra
    te = te_d * DIA
    tau = F.recepcao_na_nave(te)
    px, py = P(tau)
    tarde = te > F.T      # saiu depois do horizonte: só alcança a nave depois da virada
    s(f'<line x1="{X(te):.1f}" y1="{YE}" x2="{px:.1f}" y2="{py:.1f}" stroke="{cor_doppler(F.estica(tau))}" stroke-width="2.2" '
      + ('stroke-opacity="0.5" stroke-dasharray="5 9"/>' if tarde else 'stroke-opacity="0.8"/>'))
for tau_d in range(30, int(F.TAU_CHEG_D) + 1, 30):               # relatórios da nave
    tau = tau_d * DIA
    px, py = P(tau)
    s(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{X(F.recepcao_na_terra(tau)):.1f}" y2="{YE}" stroke="{cor_doppler(F.estica(tau))}" stroke-width="2.4" stroke-opacity="0.92"/>')
s('</g>')

# ================================================================= MAPA: eixos
linha(X0, YTC, X(F.T_CHEG), YTC, OURO, 3, dash="4 14", cap="round")
linha(X0, YE, X0, YTC - 30, FIO, 3)
for d in range(1, 12):
    linha(X0 - (16 if d % 2 == 0 else 9), Y(d), X0, Y(d), FIO, 3)
    if d % 2 == 0:
        tx(X0 - 28, Y(d) + 10, str(d), "eixo", "end")
tx(206, (YE + YTC) / 2, "DISTÂNCIA DA TERRA, EM ANOS-LUZ", "kick cz", "middle", rot=-90)

# ================================================================= MAPA: mensagens especiais
cx, cy = P(F.CARTA_TAU)
linha(X(F.CARTA_TE), YE, cx, cy, BG, 11)
linha(X(F.CARTA_TE), YE, cx, cy, AZUL, 6)
hx, hy = P(F.HORIZ_TAU)
linha(X(F.T), YE, hx, hy, BG, 12)
linha(X(F.T), YE, hx, hy, VERM, 7, dash="26 12")
linha(X(F.GEMEA_FALHA), YE, X(F.CONFIRMA_T), YTC, BG, 9)
linha(X(F.GEMEA_FALHA), YE, X(F.CONFIRMA_T), YTC, AZUL, 4, dash="6 12", cap="round")
fx, fy = P(F.TAU1)
linha(fx, fy, X(F.VE_VIRADA), YE, BG, 10)
linha(fx, fy, X(F.VE_VIRADA), YE, AMBAR, 5)
linha(X(F.T_CHEG), YTC, X(F.VE_CHEGADA), YE, BG, 10)
linha(X(F.T_CHEG), YTC, X(F.VE_CHEGADA), YE, AMBAR_HI, 5)
linha(X(F.CONFIRMA_T), YTC, X(F.RESPOSTA), YE, AMBAR_HI, 3, dash="3 11", cap="round")

# ================================================================= MAPA: a nave
curva = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
depois = f" L{X(T_FIM - 0.3):.1f},{YTC:.1f}"
s(f'<path d="{curva}{depois}" fill="none" stroke="{AMBAR}" stroke-width="34" stroke-opacity="0.17" filter="url(#brilho)" stroke-linejoin="round"/>')
s(f'<path d="{curva}{depois}" fill="none" stroke="{AMBAR}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>')
s(f'<path d="{curva}{depois}" fill="none" stroke="{AMBAR_HI}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')

def normal(tau):
    f_ = F.rapidez(tau)
    c_, s_ = math.cosh(f_), math.sinh(f_)
    n_ = math.hypot(c_, s_)
    return -s_ / n_, -c_ / n_

for tau_d in range(100, int(F.TAU_CHEG_D), 100):                 # marcas a cada 100 dias de bordo
    tau = tau_d * DIA
    px, py = P(tau)
    nx, ny = normal(tau)
    grande = tau_d % 300 == 0
    L = 32 if grande else 18
    linha(px + nx * 9, py + ny * 9, px + nx * (9 + L), py + ny * (9 + L), AMBAR, 4.5 if grande else 3)
    if grande and tau_d not in (1200, 1800):
        tx(px + nx * 56 - 4, py + ny * 56 + 10, "dia " + nb(tau_d), "marca", "end")

# ================================================================= MAPA: Terra + réguas
linha(X0, YE, X(T_FIM), YE, AZUL, 7)
s(f'<path d="M{X(T_FIM) - 4:.1f},{YE - 17} l34,17 l-34,17 z" fill="{AZUL}"/>')
tx(X0 - 30, YE + 20, "TERRA", "lugar az", "end")
tx(X0 - 30, YTC + 20, "TAU CETI", "lugar ou", "end")

y_ano, y_selo, y_dal, y_ves, y_tela = YE + 56, YE + 124, YE + 208, YE + 256, YE + 304
for a in range(0, 27):
    linha(X(a), YE, X(a), YE + 16, AZUL, 3)
    tx(X(a), y_ano, str(a), "regua az", "middle")
    tx(X(a), y_dal, str(34 + a), "regua az2", "middle")
tx(X0 - 30, y_ano + 6, "ANOS NA TERRA", "kickc az", "end")
tx(X0 - 30, y_dal, "IDADE DE DALVA", "kickc az", "end")
tx(X0 - 30, y_ves, "IDADE DE VÉSPER", "kickc am", "end")
tx(X(0), y_ves, "34", "regua am", "middle")
k = 1
while True:                                                      # aniversários de Vésper
    t_ani, _ = F.nave(float(k))
    if t_ani > T_FIM - 0.3:
        break
    linha(X(t_ani), y_ves - 36, X(t_ani), y_ves - 27, AMBAR, 3)
    tx(X(t_ani), y_ves, str(34 + k), "regua am", "middle")
    k += 1
tx(X0 - 30, y_tela, "A TERRA VÊ O DIA", "kickc am", "end")
for tau_d in range(0, 2500, 100):                                # dia de bordo visto da Terra
    tr = F.recepcao_na_terra(tau_d * DIA)
    if tr > T_FIM - 0.3:
        break
    linha(X(tr), y_tela - 37, X(tr), y_tela - 28, AMBAR, 2.5)
    if tau_d % 300 == 0 or tau_d in (100, 200):
        tx(X(tr), y_tela, nb(tau_d), "regua am", "middle")
linha(X0, y_dal - 46, X(T_FIM), y_dal - 46, FIO2, 2)
linha(X0, y_tela + 22, X(T_FIM), y_tela + 22, FIO2, 2)
Y_REGUAS_FIM = y_tela + 22
bloco(5700, y_dal - 52, 1130, 170, '<p class="mini"><b>Três réguas, um eixo.</b> As idades lado a lado valem para o mesmo instante do calendário da Terra. A última régua é a nave como a Terra a vê: quase parada perto da virada, depois cada vez mais depressa.</p>', "aparte")

def selo_terra(t, n, dx=0, rot=None):
    x = X(t)
    linha(x, YE, x + dx, y_selo - RM + 2, AZUL, 2.5)
    anel(x, YE, 9, AZUL)
    selo_svg(x + dx, y_selo, n, "t", RM)
    if rot:
        tx(x + dx + 54, y_selo + 10, rot, "nota az", "start")

selo_terra(0, 1, dx=-62)
selo_terra(F.CARTA_TE, 3, dx=-76)
selo_terra(F.T, 4, dx=72)
selo_terra(F.GEMEA_FALHA, 5, rot=f"DIA {nb(F.GEMEA_FALHA_D)}: A GÊMEA QUEBRA")
selo_terra(F.VE_VIRADA, 8, rot=f"ANO {nb(F.VE_VIRADA, 2)}: A TERRA VÊ A VIRADA")
selo_terra(F.VE_CHEGADA, 11, rot="ANO " + nb(F.VE_CHEGADA, 2))
yv = YE - 30                                                     # vigília
xa, xb = X(F.GEMEA_FALHA), X(F.VE_VIRADA)
s(f'<path d="M{xa:.1f},{yv + 12} v-12 H{xb:.1f} v12" fill="none" stroke="{BG}" stroke-width="10"/>')
s(f'<path d="M{xa:.1f},{yv + 12} v-12 H{xb:.1f} v12" fill="none" stroke="{AZUL}" stroke-width="3.5"/>')
tx((xa + xb) / 2, yv - 22, f"VIGÍLIA: {nb(F.VIGILIA, 1)} ANOS SABENDO, SEM PODER AVISAR", "vig az halo", "middle")

# ================================================================= MAPA: eventos da nave
anel(fx, fy, 18, AMBAR_HI, 6)                                    # virada
selo_svg(fx - 116, fy - 38, 6, "n", RM)
selo_svg(fx - 46, fy - 108, 7, "n", RM)
linha(fx - 86, fy - 52, fx - 17, fy - 9, AMBAR, 2.5)
linha(fx - 36, fy - 76, fx - 10, fy - 15, AMBAR, 2.5)
tx(fx - 170, fy - 100, "VIRADA", "evento am", "end")
tx(fx - 170, fy - 56, f"{nb(F.BETA_MAX * 100, 1)}% da velocidade da luz", "nota pp", "end")
tx(fx - 170, fy - 20, f"{nb(F.X1, 2)} anos-luz · dia {nb(F.TAU1_D)} de bordo", "nota pp", "end")
for beta in (0.5, 0.9):                                          # velocidades
    f_ = math.atanh(beta)
    for tau in (f_ * F.T, F.TAU_CHEG - f_ * F.T):
        px, py = P(tau)
        nx, ny = normal(tau)
        anel(px, py, 7, AMBAR_HI, 3)
        if beta == 0.5:
            continue
        tx(px + nx * 36 - 6, py + ny * 36 + 8, f"{round(beta * 100)}% de c", "marca2", "end")
anel(hx, hy, 12, VERM)                                           # o horizonte alcança a nave
for i, t_ in enumerate((f"dia {nb(F.HORIZ_TAU * F.ANO_D)} de bordo:", f"a luz do dia {nb(F.T_D, 1)} enfim", "alcança a nave")):
    tx(hx - 44, hy - 40 + 35 * i, t_, "nota vm", "end")
ax_, ay_ = X(F.T_CHEG), YTC                                      # chegada e aviso
anel(ax_, ay_, 18, AMBAR_HI, 6)
selo_svg(ax_ - 4, ay_ - 66, 9, "n", RM)
_det = f"DIA {nb(F.TAU_CHEG_D)} DE BORDO · ANO {nb(F.T_CHEG, 2)} DA TERRA"
tx(ax_ - 58, ay_ - 50, _det, "nota am", "end")
tx(ax_ - 58 - larg(_det, "nota am", 28) - 26, ay_ - 46, "CHEGADA", "evento am", "end")
qx = X(F.CONFIRMA_T)
anel(qx, ay_, 11, AZUL)
selo_svg(qx + 4, ay_ - 66, 10, "n", RM)
tx(qx + 58, ay_ - 50, f"{nb(F.CONFIRMA_APOS_CHEG_D)} DIAS DEPOIS: CHEGA O AVISO DO DIA {nb(F.GEMEA_FALHA_D)}", "nota az", "start")

def ao_longo(t0, d0, sobe, texto, cls, corpo, desloc=-14, halo=True):
    """Rótulo a 45° ao longo de uma linha de luz, deslocado perpendicularmente.
    Cada palavra é um <text> próprio (larguras medidas), para que as caixas fiquem pequenas."""
    rot = -45 if sobe else 45
    ang = math.radians(rot)
    x = X(t0) - math.sin(ang) * desloc
    y = Y(d0) + math.cos(ang) * desloc
    palavras = [w.replace("_", " ") for w in texto.split(" ")]
    for i, p_ in enumerate(palavras):
        ini = larg(" ".join(palavras[:i + 1]), cls, corpo) - larg(p_, cls, corpo)
        tx(x + math.cos(ang) * ini, y + math.sin(ang) * ini, p_, cls + (" halo" if halo else ""), "start", rot=rot)

ao_longo(F.T + 0.95, 0.95, True, f"HORIZONTE: LUZ DO_DIA {nb(F.T_D, 1)}", "notag vm", 33, desloc=48)
ao_longo(F.T + 3.0, 3.0, True, "DEPOIS DO_PRAZO: SÓ CHEGAM QUANDO A_NAVE FREIA", "nota pp", 28, desloc=96)
ao_longo(F.CARTA_TE + 0.2, 0.2, True, "A_CARTA", "nota az", 28, desloc=-12)
ao_longo(F.GEMEA_FALHA + 1.7, 1.7, True, "AVISO OFICIAL: «CONFIRMADO. NÃO DESLIGUEM NA_VIRADA.»", "nota az", 28, desloc=40)
ao_longo(F.T1 + 1.25, F.X1 - 1.25, False, f"A_NOTÍCIA DA_VIRADA DESCE {nb(F.X1, 2)} ANOS-LUZ", "notag am", 33, desloc=-20)
ao_longo(F.T_CHEG + 3.85, F.D - 3.85, False, "«Chegamos. Viramos acesa.»", "frase", 128, desloc=-152, halo=False)
ao_longo(F.CONFIRMA_T + 8.95, F.D - 8.95, False, "«AVISO RECEBIDO. JÁ_SABÍAMOS. OBRIGADA, DAL.»", "nota pp", 28, desloc=-18)
tx(X(0) + 40, YE - 150, "PARTIDA", "evento am halo", "start", rot=-90)

# ================================================================= FAIXA DO TÍTULO
s('<text x="162" y="536" class="titulo"><tspan>O que a luz </tspan><tspan class="tit-it">não alcança</tspan></text>')
reserva(150, 150, W - 150, 660)

XS = 3800
tx(XS, 208, "FICÇÃO CIENTÍFICA EM UM DIAGRAMA DE ESPAÇO-TEMPO  ·  TERRA → TAU CETI  ·  11,9 ANOS-LUZ  ·  1 g", "kick2 am")
bloco(XS, 262, 960, 380, f'<p class="abre">Uma nave que acelera sem parar a 1&nbsp;g deixa para trás toda luz que sair da Terra mais de {nb(F.T_D)} dias depois da partida. Não é distância nem defeito de antena: é geometria. Enquanto o motor queima, essa luz corre atrás dela e não chega.</p>')
bloco(XS + 1035, 262, 960, 380, '<p class="abre">Esta é a história da <i>Candeia</i>, de duas irmãs gêmeas e de uma carta enviada no dia 328: a última que podia chegar a tempo. <span class="guia">Comece pelo <b class="s t">1</b> embaixo, à esquerda, e siga os números. Azul é a Terra; âmbar é a nave.</span></p>')
leg = f'''<h4 class="am">COMO LER O MAPA</h4>
<p class="leg"><svg width="70" height="34"><path d="M4,22 L58,22" stroke="{AZUL}" stroke-width="5"/><path d="M56,13 l12,9 l-12,9 z" fill="{AZUL}"/></svg><span>Para a direita, o tempo da Terra; para cima, a distância. A luz anda sempre a 45°.</span></p>
<p class="leg"><svg width="70" height="34"><path d="M4,30 Q30,28 66,4" stroke="{AMBAR}" stroke-width="8" fill="none" stroke-linecap="round"/></svg><span>A <i>Candeia</i>, com uma marca a cada 100 dias de bordo.</span></p>
<p class="leg"><svg width="70" height="34"><path d="M6,32 L36,2 M24,32 L54,2" stroke="{cor_doppler(2)}" stroke-width="2.5"/><path d="M42,32 L70,4" stroke="{cor_doppler(9)}" stroke-width="2.5" stroke-dasharray="5 6"/></svg><span>Sobem: boletins da Terra, um a cada 30 dias; tracejados, os que saem depois do horizonte. Só aparecem os que chegam durante a viagem.</span></p>
<p class="leg"><svg width="70" height="34"><path d="M6,2 L36,32 M24,2 L54,32 M42,2 L70,30" stroke="{cor_doppler(6)}" stroke-width="2.5"/></svg><span>Descem: relatórios da nave, um a cada 30 dias de bordo.</span></p>'''
bloco(XS + 2090, 252, 940, 390, leg, "legenda")

# ================================================================= DIÁRIO DE BORDO (à frente da nave)
def cartao(x, y, w, h, n, lado, relogios, titulo, corpo, extra_cls="", num=None):
    """num = (valor, legenda, classe de cor): número de destaque que resume o cartão."""
    rel = "".join(f'<span class="rel {l}"><i>{e(r)}</i> {e(v)}</span>' for r, v, l in relogios)
    dest = f'<div class="num {num[2]}"><b>{num[0]}</b><span>{num[1]}</span></div>' if num else ""
    bloco(x, y, w, h,
          f'<div class="cab"><b class="s {lado}">{n}</b><h3>{titulo}</h3></div>'
          f'<div class="rels">{rel}</div>{dest}{corpo}', f"card {lado} {extra_cls}")

XL, YL = 520, YTC + 86
cartao(XL, YL, 660, 500, 6, "n",
       [("BORDO", f"dia {nb(F.CARTA_TAU_D, 1)}", "n"), ("TERRA", f"ano {nb(F.CARTA_T, 2)}", "t")],
       "A carta chega",
       f'<p>Viajou {nb(F.CARTA_X, 1)} anos e chega esticada {nb(F.CARTA_K, 1)} vezes: os 6 minutos de Dalva duram 1&nbsp;h&nbsp;25&nbsp;min; o laser de {nb(F.LASER_UM, 2)}&nbsp;µm é recebido em {nb(F.LASER_CHEGA_UM, 1)}&nbsp;µm. Vésper ouve a irmã em câmera lenta. Faltam {nb(F.CARTA_FOLGA_H)} horas para a virada. De um lado, uma extrapolação recusada pelo comitê; do outro, a única inspeção do motor prevista em toda a viagem.</p>')
folga("cartão 6", XL + 660, YL + 500)
Y7 = YL + 562
cartao(XL, Y7, 660, 460, 7, "n",
       [("BORDO", f"dia {nb(F.TAU1_D)}", "n"), ("TERRA", f"ano {nb(F.T1, 2)}", "t")],
       "A virada acesa",
       f'<p>O plano: desligar por 6 horas, inspecionar, girar, religar. A comandante Naíma Reis decide com Vésper: girar com o motor ligado. 180° em {nb(F.GIRO_MIN)} minutos. A bordo, o 1&nbsp;g de sempre; lá fora, {nb(F.GIRO_DV / 1000)}&nbsp;km/s de desvio lateral, corrigidos em {nb(F.GIRO_CORRIGE_H)} horas com o empuxo inclinado 1°. O motor não apaga.</p>')
folga("cartão 7", XL + 660, Y7 + 460)
# a virada acesa, em cinco instantâneos
YG = Y7 + 500
tx(XL, YG + 26, f"A VIRADA ACESA: 180° EM {nb(F.GIRO_MIN)} MINUTOS", "kick am")
for i in range(5):
    gx_, gy_ = XL + 64 + i * 133, YG + 128
    ang = -45 * i
    s(f'<g transform="translate({gx_},{gy_}) rotate({ang}) scale(1.28)">'
      f'<path d="M-30,0 L-84,-17 L-84,17 Z" fill="url(#gFeixe)"/>'
      f'<path d="M-30,-13 Q-16,0 -30,13" fill="none" stroke="{VERM}" stroke-width="5"/>'
      f'<path d="M-24,0 H22" stroke="{PAPEL}" stroke-width="6"/>'
      f'<rect x="-8" y="-9" width="22" height="18" rx="4" fill="{BG}" stroke="{AMBAR}" stroke-width="3"/>'
      f'<path d="M24,-13 Q36,0 24,13 L20,13 Q30,0 20,-13 Z" fill="{PAPEL}"/></g>')
    tx(gx_, YG + 252, f"{round(F.GIRO_MIN * i / 4)} min", "eixo", "middle")
linha(XL + 10, YG + 272, XL + 640, YG + 272, FIO, 2.5)
s(f'<path d="M{XL + 636},{YG + 263} l16,9 l-16,9 z" fill="{FIO}"/>')
bloco(XL, YG + 286, 660, 90, '<p class="mini">Viagem para a direita. O empuxo nunca cessa: 20&nbsp;min ainda acelerando, 20&nbsp;min já freando.</p>', "aparte")
folga("giro", XL + 660, YG + 376)
Y_ = YG + 414
bloco(XL, Y_, 455, 270,
      f'<h4 class="am c">O MESMO DIA, DUAS VEZES</h4><p class="mini">Dalva tinha {nb(F.IDADE0 + F.TAU1, 2)} anos quando viu a Gêmea quebrar. Vésper tem os mesmos {nb(F.IDADE0 + F.TAU1, 2)} na virada. Entre um instante e outro, a Terra andou {nb(F.ANTECEDENCIA, 1)} anos.</p>', "aparte")
folga("aparte mesmo dia", XL + 455, Y_ + 250, 60)
cartao(1260, YL, 610, 390, 9, "n",
       [("BORDO", f"dia {nb(F.TAU_CHEG_D)}", "n"), ("TERRA", f"ano {nb(F.T_CHEG, 2)}", "t")],
       "Chegada",
       f'<p>Tau Ceti. O motor é desligado pela primeira e única vez. Vésper tem {nb(F.IDADE0 + F.TAU_CHEG, 1)} anos; pelo calendário da Terra, a viagem durou {nb(F.T_CHEG, 1)}. Ela transmite: «Chegamos. Viramos acesa.»</p>')
folga("cartão 9", 1260 + 610, YL + 390)
Y10 = YL + 432
cartao(1260, Y10, 610, 330, 10, "n",
       [("BORDO", f"dia {nb(F.CONFIRMA_TAU_D)}", "n"), ("TERRA", f"ano {nb(F.CONFIRMA_T, 2)}", "t")],
       "A certeza chega",
       f'<p>O aviso oficial alcança a nave parada. A certeza viajou à velocidade da luz e chegou {nb(F.ATRASO_CERTEZA_D)} dias de bordo depois da virada.</p>')
folga("cartão 10", 1260 + 610, Y10 + 330)

# ================================================================= CANTO SUPERIOR DIREITO
bloco(3970, YL, 770, 456,
      f'<h4 class="vm">POR QUE A LUZ NÃO ALCANÇA</h4><p class="mini expl">A nave nunca passa da velocidade da luz. Mas, acelerando sempre, chega tão perto dela que um raio que parta atrasado vê a distância encolher cada vez mais devagar, sem nunca zerar. No mapa, a curva da nave tem uma assíntota a 45°: é a luz do dia {nb(F.T_D, 1)}. O que parte depois corre por baixo da curva, até a nave virar e começar a frear.</p>', "aparte")

# ---- gráfico C: o que chega à nave
CXT = 4810
CX0, CX1, CY0 = 4950, 6790, YL + 1090      # x = dia de bordo; y = dia da Terra na tela (mesma escala)
C_TAU_MAX, C_TE_MAX = 2300.0, 1000.0
PXD = (CX1 - CX0) / C_TAU_MAX
CY1 = CY0 - PXD * C_TE_MAX
def cX(tau_d): return CX0 + PXD * tau_d
def cY(te_d): return CY0 - PXD * te_d
reserva(CXT - 30, YL - 30, 6860, CY0 + 120)
tx(CXT, YL + 26, "A BORDO · O QUE CHEGA DA TERRA", "kick am")
tx(CXT, YL + 108, "A Terra congela na véspera", "h2")
tx(CXT, YL + 160, "Dia da Terra que a nave está recebendo, a cada dia de bordo", "nota cz")
for v in range(0, 1001, 200):
    linha(CX0, cY(v), CX1, cY(v), FIO2, 2)
    tx(CX0 - 16, cY(v) + 9, nb(v), "eixo", "end")
for v in range(0, 2301, 300):
    linha(cX(v), CY0, cX(v), CY0 + 12, FIO, 3)
    tx(cX(v), CY0 + 48, nb(v), "eixo", "middle")
linha(CX0, CY0, CX1, CY0, FIO, 3)
tx(CX1, CY0 + 92, "DIAS DE BORDO →", "kick cz", "end")
tx(CX0 - 110, (CY0 + CY1) / 2, "DIA DA TERRA NA TELA", "kick cz", "middle", rot=-90)
linha(cX(0), cY(0), cX(1000), cY(1000), FIO, 2.5, dash="3 9")    # sem atraso
tx(cX(640), cY(700), "se a luz não demorasse", "nota cz", "end")
for v, nome in ((F.TAU1_D, "VIRADA"), (F.TAU_CHEG_D, "CHEGADA")):
    linha(cX(v), CY0, cX(v), CY1 + 12, AMBAR, 2.5, dash="2 8")
    tx(cX(v) + 14, CY1 + 36, nome, "kick am", "start")
linha(CX0, cY(F.T_D), CX1, cY(F.T_D), VERM, 4, dash="18 10")     # o horizonte
tx(CX1, cY(F.T_D) - 18, f"HORIZONTE · DIA {nb(F.T_D, 1)}", "nota vm", "end")
N = 460
prev = None
for i in range(N + 1):
    tau_d = C_TAU_MAX * i / N
    tau = tau_d * DIA
    p = (cX(tau_d), cY(F.terra_na_tela(tau) * F.ANO_D))
    if prev:
        s(f'<line x1="{prev[0]:.1f}" y1="{prev[1]:.1f}" x2="{p[0]:.1f}" y2="{p[1]:.1f}" stroke="{cor_doppler(F.estica(tau))}" stroke-width="9" stroke-linecap="round"/>')
    prev = p
anel(cX(F.CARTA_TAU_D), cY(F.CARTA_TE_D), 14, AZUL)
selo_svg(cX(F.CARTA_TAU_D) - 40, cY(F.CARTA_TE_D) - 58, 6, "n")
tx(cX(F.CARTA_TAU_D) - 84, cY(F.CARTA_TE_D) - 48, f"a carta do dia {nb(F.CARTA_TE_D, 2)}", "nota az", "end")
tx(cX(600), cY(150), f"na virada, {nb(F.K_MAX, 0)} dias de bordo", "nota pp", "middle")
tx(cX(600), cY(150) + 35, "para cada dia de notícias", "nota pp", "middle")
anel(cX(F.HORIZ_TAU * F.ANO_D), cY(F.T_D), 12, VERM)
tx(cX(F.HORIZ_TAU * F.ANO_D) + 4, cY(F.T_D) + 52, f"dia {nb(F.HORIZ_TAU * F.ANO_D)}: o horizonte se desfaz", "nota vm", "start")
anel(cX(F.TAU_CHEG_D), cY(F.U_CHEG * F.ANO_D), 12, AMBAR_HI)
tx(cX(F.TAU_CHEG_D) - 26, cY(F.U_CHEG * F.ANO_D) - 22, f"na chegada: notícias do dia {nb(F.U_CHEG * F.ANO_D)}", "nota pp", "end")
anel(cX(F.CONFIRMA_TAU_D), cY(F.GEMEA_FALHA_D), 14, AZUL)
selo_svg(cX(F.CONFIRMA_TAU_D) + 44, cY(F.GEMEA_FALHA_D) + 44, 10, "n")
tx(CX1 + 30, cY(F.GEMEA_FALHA_D) + 118, f"o aviso do dia {nb(F.GEMEA_FALHA_D)}", "nota az", "end")
tx(CX1 + 30, cY(520), "depois da chegada: tempo real,", "nota cz", "end")
tx(CX1 + 30, cY(520) + 35, f"com {nb(F.D, 1)} anos de atraso", "nota cz", "end")

# ---- tabela: um número só
TX0, TY0, TW = 5400, CY0 + 190, 1430
reserva(TX0 - 30, TY0 - 30, TX0 + TW + 30, TY0 + 690)
tx(TX0, TY0 + 26, "NA IDA, UM NÚMERO SÓ", "kick am")
tx(TX0 - 6, TY0 + 156, "exp(τ/T)", "formulao")
tx(TX0 + 580, TY0 + 108, "τ = dias de bordo com o motor ligado", "notam")
tx(TX0 + 580, TY0 + 148, f"T = c ÷ g = {nb(F.T_D, 1)} dias", "notam")
bloco(TX0, TY0 + 186, TW, 90, '<p class="mini">O mesmo fator estica cada sinal trocado com a Terra, atrasa o relógio que um lado vê no outro e divide a massa da nave.</p>', "aparte")
cols = [0, 245, 410, 635, 960, 1215]
cab = ["DIA DE BORDO", "FATOR", "VELOCIDADE", "1 h DE TERRA DURA", "MASSA", "MOTOR"]
ytab = TY0 + 338
for cx_, c in zip(cols, cab):
    tx(TX0 + cx_, ytab, c, "kickc cz")
linha(TX0, ytab + 18, TX0 + TW, ytab + 18, FIO, 2.5)
for i, tau_d in enumerate([0, F.T_D, 2 * F.T_D, F.TAU1_D]):
    tau = tau_d * DIA
    kf = F.estica(tau)
    hh = int(kf); mm = round((kf - hh) * 60)
    if mm == 60: hh, mm = hh + 1, 0
    yy = ytab + 74 + i * 64
    vals = [nb(tau_d) + (" · virada" if i == 3 else ""), nb(kf, 2) if kf < 10 else nb(kf, 1),
            f"{nb(math.tanh(F.rapidez(tau)) * 100, 1)}% de c" if i else "0",
            f"{hh} h {mm:02d} min" if i else "1 h",
            f"{nb(F.massa_t(tau))} t", f"{nb(F.massa_t(tau) * 1000 * F.POT_KG / 1e15, 0 if i < 3 else 1)} PW"]
    for cx_, v in zip(cols, vals):
        tx(TX0 + cx_, yy, v, "tab", extra=f' style="fill:{cor_doppler(kf) if cx_ == cols[1] else PAPEL}"')
    linha(TX0, yy + 22, TX0 + TW, yy + 22, FIO2, 2)
tx(TX0, ytab + 74 + 4 * 64 + 8, f"1 PW = 10¹⁵ W. Luz do Sol que cai sobre a Terra inteira: {nb(F.SOL_NA_TERRA_W / 1e15)} PW.", "nota cz")

# ---- legenda da cor
GX0, GX1, GY = 5650, 6790, TY0 + 806
reserva(GX0 - 30, GY - 80, GX1 + 60, GY + 110)
tx(GX0, GY - 34, "COR DAS LINHAS: QUANTO O SINAL CHEGA ESTICADO", "kickc am")
s(f'<rect x="{GX0}" y="{GY}" width="{GX1 - GX0}" height="24" fill="url(#gRampa)"/>')
for kv, lab in ((1, "1×"), (2, "2×"), (4, "4×"), (8, "8×"), (F.K_MAX, nb(F.K_MAX, 1) + "×")):
    gx = GX0 + (GX1 - GX0) * math.log(kv) / math.log(F.K_MAX)
    linha(gx, GY + 24, gx, GY + 38, TXT2, 3)
    tx(gx, GY + 72, lab, "eixo", "middle" if 1 < kv < F.K_MAX else ("start" if kv == 1 else "end"))

# ================================================================= FAIXA INFERIOR — NA TERRA
YB = Y_REGUAS_FIM + 62
YFIM = 4790
# ---- gráfico B: a deriva da Gêmea
GX_ = 800                                         # início do gráfico (à direita dos cartões 1 e 2)
BX0, BX1 = 990, 2460
BY1, BY0 = YB + 232, YB + 732                   # topo e base da área de plotagem (margem 105 .. -25)
def bX(h): return BX0 + (BX1 - BX0) * h / 1000.0
def bY(m): return BY0 + (BY1 - BY0) * (m + 25) / 130.0
tx(GX_, YB + 26, "NA BANCADA DA GÊMEA · ZOOM NOS PRIMEIROS 1.000 DIAS DA TERRA", "kick az")
tx(GX_, YB + 106, "Os mesmos pontos, duas curvas", "h2")
linha(X(0), Y_REGUAS_FIM + 4, GX_, YB - 12, AZUL, 2, dash="3 9", op=0.75)          # funil de zoom
linha(X(1000 * DIA), Y_REGUAS_FIM + 4, BX1 + 10, YB - 12, AZUL, 2, dash="3 9", op=0.75)
linha(X(0), YE + 22, X(1000 * DIA), YE + 22, AZUL, 5, op=0.6)
s(f'<rect x="{bX(F.U1 * F.ANO_D):.1f}" y="{BY1}" width="{BX1 - bX(F.U1 * F.ANO_D):.1f}" height="{BY0 - BY1}" fill="url(#hach)"/>')
for m in (0, 25, 50, 75, 100):
    linha(BX0, bY(m), BX1, bY(m), FIO2, 2)
    tx(BX0 - 16, bY(m) + 9, str(m), "eixo", "end")
linha(BX0, bY(0), BX1, bY(0), VERM, 3.5)
tx(BX0 + 14, bY(0) + 44, "0 = TRINCA AO SER RELIGADA", "nota vm")
tx(BX0 - 96, (BY0 + BY1) / 2, "MARGEM PARA RELIGAR", "kickc cz", "middle", rot=-90)
for h in range(0, 1001, 100):
    linha(bX(h), BY0, bX(h), BY0 + 12, FIO, 3)
    tx(bX(h), BY0 + 46, nb(h), "eixo", "middle")
linha(BX0, BY0, BX1, BY0, FIO, 3)
tx(BX0 - 30, BY0 + 46, "GÊMEA, DIA", "kickc az", "end")
tx(BX0 - 30, BY0 + 96, "CANDEIA, DIA", "kickc am", "end")
for tau_d in range(0, 700, 100):                # uso do motor da nave no mesmo instante da Terra
    td = F.T_D * math.sinh(tau_d / F.T_D)
    if td > 1000: break
    linha(bX(td), BY0 + 60, bX(td), BY0 + 70, AMBAR, 3)
    tx(bX(td), BY0 + 100, nb(tau_d), "eixo am", "middle")
tx((bX(F.T_D * math.sinh(500 / F.T_D)) + bX(F.T_D * math.sinh(600 / F.T_D))) / 2, BY0 + 100, "envelhece mais devagar", "nota am", "middle")

def curva_b(fn, h0, h1):
    return "M" + " L".join(f"{bX(h):.1f},{bY(fn(h)):.1f}" for h in [h0 + (h1 - h0) * i / 160 for i in range(161)])
s(f'<path d="{curva_b(GM.projeto, 0, 1000)}" fill="none" stroke="{TXT2}" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>')
tx(bX(925), bY(GM.projeto(925)) - 20, "previsto no projeto", "nota cz", "end")
s(f'<path d="{curva_b(GM.comite, 0, 1000)}" fill="none" stroke="{PAPEL}" stroke-width="4" stroke-dasharray="16 10"/>')
tx(bX(925), bY(GM.comite(925)) - 66, f"ajuste do comitê: satura e deixa {nb(GM.COM_VIRADA)} pontos de sobra na virada", "nota pp", "end")
h_ = [GM.ULTIMO + (1000 - GM.ULTIMO) * i / 80 for i in range(81)]
faixa = "M" + " L".join(f"{bX(h):.1f},{bY(GM.dalva(h, GM.K_DALVA - 2 * GM.SIG_K)):.1f}" for h in h_) + " L" + \
        " L".join(f"{bX(h):.1f},{bY(GM.dalva(h, GM.K_DALVA + 2 * GM.SIG_K)):.1f}" for h in reversed(h_)) + " Z"
s(f'<clipPath id="clipB"><rect x="{BX0}" y="{BY1}" width="{BX1 - BX0}" height="{BY0 - BY1}"/></clipPath>')
s(f'<g clip-path="url(#clipB)"><path d="{faixa}" fill="{AZUL}" fill-opacity="0.22"/>')
s(f'<path d="{curva_b(GM.dalva, 0, 1000)}" fill="none" stroke="{AZUL}" stroke-width="5"/></g>')
for h, y in GM.ANTES:
    s(f'<circle cx="{bX(h):.1f}" cy="{bY(y):.1f}" r="7" fill="{AZUL_HI}"/>')
for h, y in GM.DEPOIS:
    if y > -23:
        s(f'<circle cx="{bX(h):.1f}" cy="{bY(y):.1f}" r="5.5" fill="{BG}" stroke="{AZUL}" stroke-width="2.5"/>')
tx(bX(18), bY(52), "medido até a carta", "nota az", "start")
tx(bX(440), bY(7), "medido depois", "nota az", "start")
anel(bX(GM.ZERO_DALVA), bY(0), 13, AZUL)
tx(bX(GM.ZERO_DALVA) - 26, bY(0) + 44, f"ajuste de Dalva: zero no dia {nb(GM.ZERO_DALVA)}", "nota az", "end")
tx(bX(GM.ZERO_DALVA) - 26, bY(0) + 80, f"(entre {nb(round(GM.ZERO_CEDO, -1))} e {nb(round(GM.ZERO_TARDE, -1))})", "nota az", "end")
def marco_b(h, cor, n, rot, dx=0, anc="start", dash=None):
    linha(bX(h), BY0, bX(h), BY1 - 22, cor, 3, dash=dash)
    selo_svg(bX(h) + dx, BY1 - 50, n, "t")
    tx(bX(h) + dx + (46 if anc == "start" else -46), BY1 - 40, rot, "nota " + ("vm" if cor == VERM else "az"), anc)
marco_b(F.CARTA_TE_D, AZUL, 3, f"A CARTA · DIA {nb(F.CARTA_TE_D, 2)}", dx=-34, anc="end")
marco_b(F.T_D, VERM, 4, f"O PRAZO · DIA {nb(F.T_D, 1)}", dx=34, dash="14 8")
marco_b(F.GEMEA_FALHA_D, AZUL, 5, f"A GÊMEA QUEBRA · DIA {nb(F.GEMEA_FALHA_D)}", anc="end")
tx(bX(380), BY1 + 42, "DAQUI EM DIANTE, NADA CHEGA À NAVE ANTES DA VIRADA", "kickc cz halo", "start")

# ---- cartões da Terra
CW = 530
Y2C = YB + 690
cartao(180, YB, CW, 640, 1, "t",
       [("TERRA", "dia 0", "t"), ("BORDO", "dia 0", "n")],
       "Partida",
       f'<p>A <i>Candeia</i> acende o motor de fótons rumo a Tau Ceti: {nb(F.TAU1_D)} dias acelerando a 1&nbsp;g, uma virada, {nb(F.TAU1_D)} dias freando. A bordo, 24 pessoas; na propulsão, Vésper Moura, 34 anos. Em órbita do Sol, no mesmo segundo, sua irmã gêmea, Dalva, liga a Candeia-B: uma réplica do motor presa a uma bancada, para envelhecer igual. Todos a chamam de Gêmea.</p>')
cartao(180, Y2C, CW, YFIM - Y2C, 2, "t",
       [("TERRA", f"dias 0 a {GM.ULTIMO}", "t")],
       "A deriva",
       f'<p>A cada {GM.PASSO} dias, Dalva ensaia uma amostra da estrutura da bobina. A margem cai o dobro do previsto. O comitê ajusta uma curva que satura, porque a radiação enfraquece junto com o motor, e vê sobra de {nb(GM.COM_VIRADA)} pontos na virada. Dalva desconta a parte prevista e acha uma reta: zero perto do dia {nb(round(GM.ZERO_DALVA, -1))}. No dia 327, o comitê vota contra o aviso.</p>')
reserva(150, YB - 30, 2530, YFIM)

# ---- a carta
LX, LW = 2590, 880
hh_ = int(F.CARTA_ANTES_PRAZO_H); mm_ = round((F.CARTA_ANTES_PRAZO_H - hh_) * 60)
carta = f'''<div class="cab"><b class="s t">3</b><h3>A carta</h3></div>
<div class="rels"><span class="rel t"><i>TERRA</i> dia {nb(F.CARTA_TE_D, 2)}</span><span class="rel n"><i>BORDO</i> dia {nb(F.tau_de_t(F.CARTA_TE) * F.ANO_D, 1)}</span></div>
<p class="ct">Vé, é a Dalva. Isto não é boletim: o comitê votou contra.</p>
<p class="ct">A estrutura da bobina da Gêmea está perdendo margem mais rápido que o previsto. O comitê diz que satura, porque o motor enfraquece com a nave. Eu descontei a parte prevista e sobrou uma reta. Reta não satura. Pela minha conta, perto do dia {nb(round(GM.ZERO_DALVA, -1))} a bobina ainda aguenta ficar ligada, mas não aguenta mais ser religada.</p>
<p class="ct">Vocês vão desligar no dia {nb(F.TAU1_D)} para virar. Não desliguem. Virem acesa.</p>
<p class="ct">Tenho só {GM.ULTIMO} dias de dados e posso estar errada.</p>
<p class="ct g">Mas, se eu esperar a certeza, a certeza não alcança vocês.</p>
<p class="rod">Enviada pelo canal de família {hh_}&nbsp;h&nbsp;{mm_:02d}&nbsp;min antes do último instante capaz de chegar à nave antes da virada: o dia {nb(F.U1 * F.ANO_D, 2)}.</p>'''
bloco(LX, YB, LW, YFIM - YB, carta, "card t carta")

# ---- cartões 8 e 11, provérbio
RX, RW, RP = 3550, 590, 632
HR = 680
cartao(RX, YB, RW, HR, 4, "t",
       [("TERRA", f"dia {nb(F.T_D, 1)}", "t"), ("BORDO", f"dia {nb(F.tau_de_t(F.T) * F.ANO_D, 1)}", "n")],
       "O horizonte fecha",
       f'<p>É quanto vale c ÷ g. A luz que sai da Terra depois desse instante persegue a nave sem alcançá-la enquanto o motor queimar. Vista de bordo, a Terra parece cair num buraco negro: cada vez mais lenta, mais vermelha, congelada na véspera do dia 354. Na Terra, chamam isso de Prazo. Quem tinha algo a dizer, disse antes.</p>',
       num=(nb(F.T_D, 1), "dias: o Prazo", "vmn"))
cartao(RX + RP, YB, RW, HR, 5, "t",
       [("TERRA", f"dia {nb(F.GEMEA_FALHA_D)}", "t"), ("BORDO", f"dia {nb(F.NAVE_NA_FALHA_D)}", "n")],
       "A Gêmea quebra",
       f'<p>Na bancada o tempo não atrasa: a Gêmea chega primeiro ao dia da virada. Desliga, espera 6 horas, religa, e a estrutura da bobina trinca na rampa. Agora há prova. O aviso oficial parte na hora, {nb(F.GEMEA_FALHA_D - F.T_D)} dias depois do Prazo. O motor da <i>Candeia</i> só chegará ao dia {nb(F.TAU1_D)} no ano {nb(F.T1, 2)}. A Terra sabe com {nb(F.ANTECEDENCIA, 1)} anos de antecedência. Não pode avisar.</p>',
       num=(nb(F.ANTECEDENCIA, 1), "anos de antecedência", ""))
cartao(RX + 2 * RP, YB, RW, HR, 8, "t",
       [("TERRA", f"ano {nb(F.VE_VIRADA, 2)}", "t"), ("BORDO", f"dia {nb(F.tau_de_t(F.VE_VIRADA) * F.ANO_D)}", "n")],
       "Fim da vigília",
       f'<p>Por {nb(F.VIGILIA, 1)} anos a Terra assistiu à nave em câmera cada vez mais lenta, sabendo o que a esperava no dia {nb(F.TAU1_D)}. A telemetria da virada enfim chega: empuxo contínuo durante todo o giro. Junto, uma linha de Vésper: «Ouvi você. Vamos virar acesa.» Dalva tem {nb(F.IDADE0 + F.VE_VIRADA, 1)} anos.</p>',
       num=(nb(F.VIGILIA, 1), "anos de vigília", ""))
cartao(RX + 3 * RP, YB, RW, HR, 11, "t",
       [("TERRA", f"ano {nb(F.VE_CHEGADA, 2)}", "t"), ("BORDO", f"dia {nb(F.tau_de_t(F.VE_CHEGADA) * F.ANO_D)}", "n")],
       "«Chegamos»",
       f'<p>A notícia desce {nb(F.D, 1)} anos-luz. Dalva tem {nb(F.IDADE0 + F.VE_CHEGADA, 1)} anos; a irmã que fala na gravação tem {nb(F.IDADE0 + F.TAU_CHEG, 1)}. A viagem que durou {nb(F.TAU_CHEG, 2)} anos para uma durou {nb(F.VE_CHEGADA, 1)} anos de espera para a outra. Nove meses depois vem a resposta ao aviso oficial: «Já sabíamos. Obrigada, Dal.»</p>',
       num=(nb(F.VE_CHEGADA, 1), "anos de espera", ""))
bloco(RX + 4 * RP + 40, YB + 4, W - 170 - (RX + 4 * RP + 40), 540, '<p class="prov">«Candeia que vai à frente alumia duas vezes.»</p><p class="provf">PROVÉRBIO</p>', "")

# ---- a nave (esquema)
YS = BY0 + 150
NX, NKX, NKY = GX_ + 30, 1.2, 0.76     # canto esquerdo e escalas (desenho sem escala, alongado)
eixo = YS + 280
linha(GX_, YS, 2470, YS, AMBAR, 3)
tx(GX_, YS + 52, "A CANDEIA NA PARTIDA · ESQUEMA SEM ESCALA", "kick am")
def nx_(v): return NX + NKX * v
def ny_(v): return eixo + NKY * v
g = []
g.append(f'<path d="M{nx_(330):.0f},{eixo} L{nx_(0):.0f},{ny_(-105):.0f} L{nx_(0):.0f},{ny_(105):.0f} Z" fill="url(#gFeixe)"/>')
g.append(f'<path d="M{nx_(300):.0f},{ny_(-150):.0f} Q{nx_(470):.0f},{eixo} {nx_(300):.0f},{ny_(150):.0f}" fill="none" stroke="{PAPEL}" stroke-width="4"/>')
g.append(f'<ellipse cx="{nx_(318):.0f}" cy="{eixo}" rx="15" ry="{143 * NKY:.0f}" fill="none" stroke="{VERM}" stroke-width="9"/>')
g.append(f'<path d="M{nx_(385):.0f},{ny_(-13):.0f} H{nx_(1130):.0f} M{nx_(385):.0f},{ny_(13):.0f} H{nx_(1130):.0f}" stroke="{PAPEL}" stroke-width="3" fill="none"/>')
zz = "M" + " L".join(f"{nx_(385 + i * 17.74):.1f},{ny_(13 if i % 2 else -13):.1f}" for i in range(43))
g.append(f'<path d="{zz}" stroke="{PAPEL}" stroke-width="2" fill="none" stroke-opacity="0.7"/>')
for sg in (-1, 1):
    g.append(f'<path d="M{nx_(470):.0f},{ny_(sg * 13):.0f} L{nx_(500):.0f},{ny_(sg * 120):.0f} L{nx_(690):.0f},{ny_(sg * 120):.0f} L{nx_(720):.0f},{ny_(sg * 13):.0f} Z" fill="{BG2}" stroke="{PAPEL}" stroke-width="3"/>')
    for i in range(1, 10):
        g.append(f'<line x1="{nx_(470 + i * 25):.0f}" y1="{ny_(sg * 16):.0f}" x2="{nx_(478 + i * 23.4):.0f}" y2="{ny_(sg * 118):.0f}" stroke="{PAPEL}" stroke-width="1.5" stroke-opacity="0.5"/>')
for i in range(4):
    for sg in (-1, 1):
        g.append(f'<rect x="{nx_(760 + i * 84):.0f}" y="{ny_(sg * 62 - 46):.0f}" width="{74 * NKX:.0f}" height="{92 * NKY:.0f}" rx="{46 * NKY:.0f}" fill="{BG2}" stroke="{AMBAR}" stroke-width="4"/>')
g.append(f'<rect x="{nx_(1130):.0f}" y="{ny_(-44):.0f}" width="{110 * NKX:.0f}" height="{88 * NKY:.0f}" rx="10" fill="{BG2}" stroke="{PAPEL}" stroke-width="4"/>')
for i in range(4):
    g.append(f'<rect x="{nx_(1146 + i * 22):.0f}" y="{ny_(-10):.0f}" width="{12 * NKX:.0f}" height="{20 * NKY:.0f}" fill="{AMBAR_HI}"/>')
g.append(f'<path d="M{nx_(1275):.0f},{ny_(-118):.0f} Q{nx_(1322):.0f},{eixo} {nx_(1275):.0f},{ny_(118):.0f} L{nx_(1264):.0f},{ny_(118):.0f} Q{nx_(1302):.0f},{eixo} {nx_(1264):.0f},{ny_(-118):.0f} Z" fill="{PAPEL}"/>')
g.append(f'<line x1="{nx_(1240):.0f}" y1="{eixo}" x2="{nx_(1286):.0f}" y2="{eixo}" stroke="{PAPEL}" stroke-width="4"/>')
s("".join(g))
def chama(x, y, x2, y2, t1, t2, anc="start", cls="nota pp"):
    linha(x, y, x2, y2, TXT2, 2)
    s(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="{TXT2}"/>')
    dx = 12 if anc == "start" else -12
    tx(x2 + dx, y2 + 9, t1, cls, anc)
    if t2:
        tx(x2 + dx, y2 + 44, t2, "nota cz", anc)
YT_, YB_ = eixo - 178, eixo + 140
chama(nx_(70), ny_(-20), nx_(70), YT_, "FEIXE DE FÓTONS", f"{nb(F.POT0_W / 1e15)} PW")
chama(nx_(322), ny_(-143), nx_(400), YT_, "BOBINA DO BOCAL", "onde mora o problema", cls="nota vm")
chama(nx_(1185), ny_(-44), nx_(850), YT_, "HABITAT", "24 pessoas")
chama(nx_(1286), ny_(-108), nx_(1286), YT_, "ESCUDO", "de proa", anc="end")
chama(nx_(595), ny_(120), nx_(560), YB_, "RADIADORES", None, anc="end")
chama(nx_(925), ny_(108), nx_(800), YB_, "TANQUES", f"{nb(F.COMB_T)} t, metade antimatéria")

# ---- a conta inteira
QY = YB + 720
form = f'''<h4 class="am">A CONTA INTEIRA</h4>
<pre class="form"><b>T = c ÷ g = {nb(F.T_D, 1)} dias = {nb(F.T, 4)} ano</b>
<i>nave acelerando; τ = tempo de bordo</i>
  t = T·senh(τ/T)
  x = c·T·[cosh(τ/T) − 1]
  v = c·tgh(τ/T)
<i>dia da Terra que a nave recebe</i>
  T·[1 − exp(−τ/T)]   nunca passa de T
<i>dia em que a Terra recebe a nave</i>
  T·[exp(τ/T) − 1]
<i>massa, com motor de fótons ideal</i>
  m = m₀·exp(−τ/T)
<i>na freada, a rapidez τ/T desce de volta a zero</i></pre>'''
bloco(RX, QY, 760, YFIM - QY, form, "aparte")

# ---- a nave queima a si mesma (massa)
MXT = RX + 810
MX0, MX1, MY0 = MXT + 20, MXT + 880, YFIM - 110
MY1 = QY + 230
def mX(d): return MX0 + (MX1 - MX0) * d / F.TAU_CHEG_D
def mY(m): return MY0 + (MY1 - MY0) * m / F.M0_T
reserva(MXT - 30, QY - 30, MX1 + 60, YFIM)
tx(MXT, QY + 26, "EQUAÇÃO DO FOGUETE", "kick am")
tx(MXT, QY + 106, "A Candeia queima a si mesma", "h2")
ds = [F.TAU_CHEG_D * i / 120 for i in range(121)]
area = f"M{mX(0):.1f},{MY0} " + " ".join(f"L{mX(d):.1f},{mY(F.massa_t(d * DIA)):.1f}" for d in ds) + f" L{mX(F.TAU_CHEG_D):.1f},{MY0} Z"
s(f'<path d="{area}" fill="url(#gVela)"/>')
s('<path d="M' + " L".join(f"{mX(d):.1f},{mY(F.massa_t(d * DIA)):.1f}" for d in ds) + f'" fill="none" stroke="{AMBAR_HI}" stroke-width="4"/>')
linha(MX0, MY0, MX1 + 20, MY0, FIO, 3)
linha(mX(F.TAU1_D), MY0, mX(F.TAU1_D), MY0 - 170, AMBAR, 2.5, dash="2 8")
for d, lab in ((0, "0"), (F.TAU1_D, nb(F.TAU1_D)), (F.TAU_CHEG_D, nb(F.TAU_CHEG_D))):
    linha(mX(d), MY0, mX(d), MY0 + 12, FIO, 3)
    tx(mX(d), MY0 + 48, lab, "eixo", "middle")
tx(MX1 + 20, MY0 + 92, "DIAS DE BORDO →", "kick cz", "end")
tx(mX(0) + 46, mY(F.M0_T) + 24, f"PARTIDA  {nb(F.M0_T)} t", "nota pp")
tx(mX(F.TAU1_D) + 16, MY0 - 182, f"VIRADA  {nb(F.M_VIRADA_T)} t", "nota pp")
tx(mX(F.TAU1_D) + 16, MY0 - 146, f"restam {nb(F.M_VIRADA_T / F.M0_T * 100, 1)}%", "nota cz")
tx(mX(F.TAU_CHEG_D), MY0 - 62, f"CHEGADA  {nb(F.M_SECA_T)} t", "nota pp", "end")
tx(mX(F.TAU_CHEG_D), MY0 - 26, f"de cada {nb(F.RAZAO_MASSA)} t que partem, 1 chega", "nota cz", "end")

# ---- o que é inventado
IX, IW = RX + 1790, 890
inv = f'''<h4 class="vm">INVENTADO E DECLARADO</h4>
<p class="mini"><b>1.</b> Um motor de fótons perfeito: aniquila matéria e antimatéria e joga toda a energia para trás, em feixe. A 1&nbsp;g, são {nb(F.POT_KG / 1e9, 2)}&nbsp;GW por quilo de nave: {nb(F.POT0_W / 1e15)}&nbsp;PW na partida, {nb(F.POT0_W / F.SOL_NA_TERRA_W, 1)} vezes a luz do Sol que cai sobre a Terra.</p>
<p class="mini"><b>2.</b> {nb(F.ANTIMAT_T)}&nbsp;t de antimatéria. Energia total: {nb(F.ENERGIA_J / 1e25, 1)}&nbsp;×&nbsp;10²⁵&nbsp;J, o que a Terra recebe do Sol em {nb(F.ENERGIA_ANOS_SOL_TERRA, 1)} anos.</p>
<p class="mini"><b>3.</b> Um escudo de proa: a {nb(F.BETA_MAX * 100, 1)}% de c, o gás interestelar (0,1 átomo por cm³, suposto) vira um feixe de prótons de {nb(F.E_PROTON_GEV, 1)}&nbsp;GeV e {nb(F.FLUXO_PROA / 1000)}&nbsp;kW/m², {nb(F.FLUXO_SOIS)} vezes a luz do Sol na órbita da Terra.</p>
<p class="mini"><b>4.</b> A bobina e sua fragilidade, o comitê, as irmãs.</p>'''
nao = f'''<h4 class="az">O QUE NÃO É</h4>
<p class="mini">A cinemática. Curva, horizonte, atrasos, esticamentos e idades saem da relatividade restrita, de 1905, aplicada a uma aceleração constante; nenhum número foi ajustado à mão. Tau Ceti fica mesmo a {nb(F.D, 1)} anos-luz. Um ano = 365,25 dias; g = 9,80665 m/s²; relógios mostrados lado a lado são simultâneos no referencial da Terra.</p>'''
bloco(IX, QY, IW, YFIM - QY, inv, "aparte")
bloco(IX + IW + 50, QY, W - 170 - (IX + IW + 50), YFIM - QY, nao, "aparte")

# ================================================================= MALHA DE CRUZES (anos × anos-luz)
cruzes = []
for a in range(0, 27):
    for d in range(1, 12):
        x, y = X(a), Y(d)
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in RETS):
            continue
        cruzes.append(f"M{x - 7},{y} h14 M{x},{y - 7} v14")
CRUZES = f'<path d="{" ".join(cruzes)}" stroke="#343b4b" stroke-width="2" fill="none"/>'

# ================================================================= MONTAGEM
CSS = f'''
@font-face{{font-family:"Fraunces";src:url("../fontes/Fraunces/Fraunces-Variable.ttf") format("truetype");font-weight:100 900;font-style:normal}}
@font-face{{font-family:"Fraunces";src:url("../fontes/Fraunces/Fraunces-Italic-Variable.ttf") format("truetype");font-weight:100 900;font-style:italic}}
@font-face{{font-family:"Archivo";src:url("../fontes/Archivo/Archivo-Variable.ttf") format("truetype");font-weight:100 900;font-stretch:62% 125%;font-style:normal}}
@font-face{{font-family:"Archivo";src:url("../fontes/Archivo/Archivo-Italic-Variable.ttf") format("truetype");font-weight:100 900;font-stretch:62% 125%;font-style:italic}}
@font-face{{font-family:"JetBrains Mono";src:url("../fontes/JetBrainsMono/JetBrainsMono-Variable.ttf") format("truetype");font-weight:100 800;font-style:normal}}
html,body{{margin:0;padding:0;background:{BG}}}
#poster{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{BG};font-family:"Archivo";color:{TXT}}}
#poster>svg{{position:absolute;left:0;top:0}}
svg text{{font-family:"Archivo";fill:{TXT}}}
.titulo{{font-family:"Fraunces";font-size:400px;font-weight:560;fill:{PAPEL};letter-spacing:-8px;font-variation-settings:"opsz" 144,"SOFT" 30,"WONK" 0}}
.tit-it{{font-style:italic;font-weight:470;fill:{AMBAR};font-variation-settings:"opsz" 144,"SOFT" 60,"WONK" 1}}
.h2{{font-family:"Fraunces";font-size:66px;font-weight:520;fill:{PAPEL};letter-spacing:-.5px;font-variation-settings:"opsz" 72,"SOFT" 30}}
.kick{{font-size:26px;font-weight:700;font-stretch:112%;letter-spacing:2.8px}}
.kickc{{font-size:26px;font-weight:700;font-stretch:86%;letter-spacing:1.8px}}
.kick2{{font-size:30px;font-weight:650;font-stretch:118%;letter-spacing:5px}}
.eixo{{font-size:27px;font-weight:500;font-stretch:88%;fill:{TXT2}}}
.regua{{font-size:28px;font-weight:600;font-stretch:84%}}
.marca{{font-size:27px;font-weight:700;font-stretch:84%;fill:{AMBAR}}}
.marca2{{font-size:27px;font-weight:500;font-stretch:88%;fill:{AMBAR_HI}}}
.lugar{{font-size:62px;font-weight:800;font-stretch:66%;letter-spacing:2px}}
.evento{{font-size:76px;font-weight:800;font-stretch:66%;letter-spacing:3px}}
.vig{{font-size:50px;font-weight:800;font-stretch:68%;letter-spacing:2.5px}}
.nota{{font-size:28px;font-weight:550;font-stretch:90%;letter-spacing:.4px}}
.notag{{font-size:33px;font-weight:650;font-stretch:88%;letter-spacing:1px}}
.notam{{font-family:"JetBrains Mono";font-size:27px;font-weight:400;fill:{TXT2}}}
.tab{{font-size:31px;font-weight:550;font-stretch:88%}}
.selo{{font-size:32px;font-weight:800;font-stretch:78%;fill:{BG}}}
.selog{{font-size:38px;font-weight:800;font-stretch:78%;fill:{BG}}}
.frase{{font-family:"Fraunces";font-style:italic;font-size:128px;font-weight:430;fill:{AMBAR_HI};letter-spacing:-1.5px;font-variation-settings:"opsz" 144,"SOFT" 60,"WONK" 1}}
.formulao{{font-family:"JetBrains Mono";font-size:108px;font-weight:300;fill:{AMBAR}}}
.az{{fill:{AZUL}}} .az2{{fill:#6298d6}} .am{{fill:{AMBAR}}} .vm{{fill:{VERM}}} .ou{{fill:{OURO}}} .cz{{fill:{TXT2}}} .pp{{fill:{PAPEL}}}
.halo{{paint-order:stroke;stroke:{BG};stroke-width:10px;stroke-linejoin:round}}
.blk{{position:absolute;box-sizing:border-box}}
.blk p{{margin:0}}
.abre{{font-family:"Fraunces";font-size:44px;line-height:59px;font-weight:360;color:{PAPEL};font-variation-settings:"opsz" 40,"SOFT" 40}}
.abre i{{font-style:italic}}
.abre .guia{{color:{TXT2}}}
b.s{{display:inline-block;width:60px;height:60px;line-height:61px;border-radius:50%;text-align:center;font-family:"Archivo";font-size:32px;font-weight:800;font-stretch:78%;color:{BG};font-style:normal;flex:none}}
b.s.t{{background:{AZUL}}} b.s.n{{background:{AMBAR}}}
.abre b.s{{width:50px;height:50px;line-height:51px;font-size:28px;vertical-align:5px;margin:0 3px}}
.card{{border-top:3px solid {FIO};padding-top:20px}}
.card.t{{border-top-color:{AZUL}}} .card.n{{border-top-color:{AMBAR}}}
.cab{{display:flex;align-items:center;gap:16px}}
.card h3{{margin:0;font-family:"Archivo";font-size:58px;line-height:60px;font-weight:800;font-stretch:66%;letter-spacing:.8px;text-transform:uppercase;color:{PAPEL}}}
.rels{{margin:14px 0 16px 0;display:flex;flex-wrap:wrap;gap:4px 24px;font-family:"JetBrains Mono";font-size:26px;line-height:34px;font-weight:500}}
.rel i{{font-style:normal;font-weight:700}}
.rel.t{{color:{AZUL}}} .rel.n{{color:{AMBAR}}}
.card p{{font-size:32px;line-height:43px;font-weight:400;color:{TXT}}}
.card p i, .mini i, .leg i{{font-style:italic}}
h4{{margin:0 0 12px 0;font-family:"Archivo";font-size:26px;line-height:34px;font-weight:700;font-stretch:112%;letter-spacing:2.8px}}
h4.am{{color:{AMBAR}}} h4.vm{{color:{VERM}}} h4.az{{color:{AZUL}}}
h4.sep{{margin-top:24px}}
h4.c{{font-stretch:88%;letter-spacing:2px}}
.mini{{font-size:30px;line-height:41px;color:{TXT}}}
.mini b{{color:{PAPEL};font-weight:700}}
.aparte .mini + .mini{{margin-top:10px}}
.mini.expl{{font-size:33px;line-height:45px}}
.num{{display:flex;align-items:baseline;gap:16px;margin:0 0 10px 0}}
.num b{{font-family:"Archivo";font-size:116px;line-height:112px;font-weight:800;font-stretch:62%;letter-spacing:-1px;color:{PAPEL}}}
.num span{{font-size:27px;line-height:32px;font-weight:700;font-stretch:88%;letter-spacing:1.6px;text-transform:uppercase;color:{TXT2}}}
.num.vmn b{{color:{VERM}}}
.leg{{display:flex;gap:20px;align-items:flex-start;font-size:30px;line-height:38px;color:{TXT};margin:0 0 14px 0 !important}}
.leg svg{{flex:none;margin-top:2px}}
.carta .ct{{font-family:"Fraunces";font-style:italic;font-size:41px;line-height:57px;font-weight:380;color:{AZUL_HI};margin:0 0 22px 0;font-variation-settings:"opsz" 36,"SOFT" 60,"WONK" 1}}
.carta .ct.g{{font-size:88px;line-height:95px;font-weight:420;color:{PAPEL};margin:34px 0 34px 0;letter-spacing:-1px;font-variation-settings:"opsz" 96,"SOFT" 60,"WONK" 1}}
.carta .rod{{font-size:27px;line-height:36px;color:{TXT2};border-top:2px solid {FIO};padding-top:16px}}
.prov{{font-family:"Fraunces";font-style:italic;font-size:94px;line-height:100px;font-weight:400;color:{AMBAR_HI};letter-spacing:-.6px;font-variation-settings:"opsz" 96,"SOFT" 60,"WONK" 1}}
.provf{{margin-top:24px !important;font-size:26px;font-weight:700;font-stretch:112%;letter-spacing:2.8px;color:{TXT2}}}
pre.form{{margin:0;font-family:"JetBrains Mono";font-size:30px;line-height:45px;color:{PAPEL};font-weight:400;white-space:pre}}
pre.form b{{color:{AMBAR};font-weight:600}}
pre.form i{{font-style:normal;color:{TXT2};font-size:25px}}
'''

DEFS = f'''<defs>
<radialGradient id="gFundo" cx="38%" cy="42%" r="75%"><stop offset="0" stop-color="#131827"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<linearGradient id="gPipa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c2132"/><stop offset="1" stop-color="#121622"/></linearGradient>
<linearGradient id="gRampa" x1="0" y1="0" x2="1" y2="0">{"".join(f'<stop offset="{u}" stop-color="rgb{c}"/>' for u, c in RAMPA)}</linearGradient>
<linearGradient id="gFeixe" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="{AMBAR_HI}" stop-opacity="0.95"/><stop offset="0.25" stop-color="{AMBAR}" stop-opacity="0.6"/><stop offset="1" stop-color="{AMBAR}" stop-opacity="0"/></linearGradient>
<linearGradient id="gVela" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{AMBAR}" stop-opacity="0.9"/><stop offset="1" stop-color="{VERM}" stop-opacity="0.75"/></linearGradient>
<pattern id="hach" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="18" height="18" fill="#141824"/><line x1="0" y1="0" x2="0" y2="18" stroke="#232938" stroke-width="5"/></pattern>
<filter id="brilho" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="16"/></filter>
</defs>'''

partes = SVG[:2] + [CRUZES] + SVG[2:]
doc = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="tela" content="{W}x{H}">
<title>O que a luz não alcança</title>
<style>{CSS}</style>
</head>
<body>
<div id="poster">
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{DEFS}
{chr(10).join(partes)}
</svg>
{chr(10).join(BLOCOS)}
</div>
</body>
</html>
'''
with open(SAIDA, "w", encoding="utf-8") as fh:
    fh.write(doc)
if PEDIDOS:
    json.dump(PEDIDOS, open(os.path.join(AQUI, "_pedidos.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"  {len(PEDIDOS)} larguras estimadas: rode medir.py e gere de novo")
print("ok:", os.path.normpath(SAIDA), f"{len(doc) / 1024:.0f} kB")
