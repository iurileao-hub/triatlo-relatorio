"""Gera out/poster.html — PUPILA.
Uso: python3 out/src/gerar.py   (só biblioteca padrão)
Todos os números vêm de fisica.py; as imagens (Terra, Aracê b) vêm de terra.py."""
import math, datetime, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import fisica as F
import terra as T
from png import data_uri

W, H = 4950, 7000
M = 200
BG = "#0B0C10"; INK = "#ECE5D8"; INK2 = "#AAA398"; INK3 = "#77726A"; GRID = "#2B2D34"
RED = "#FF3B2E"; REDT = "#FF5A4A"; GOLD = "#E9B85F"; GOLDT = "#F0C677"; PAPER = "#15171D"

# ---------------------------------------------------------------- formatação pt-BR
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
def num(x, nd=0):
    s = f"{x:,.{nd}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")
def num4(x, nd=0):
    """como num, mas sem separador de milhar para números de 4 dígitos (norma)"""
    s = num(x, nd)
    return s.replace(".", "") if 1000 <= abs(x) < 10000 else s
def sci(x, nd=1):
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10**e
    if round(m, nd) >= 10: m /= 10; e += 1
    return f"{num(m, nd)} × 10{str(e).translate(SUP)}"
def sci_fr(x, nd=1):
    """notação científica para Fraunces (sem sobrescritos 5-9): expoente em tspan"""
    e = int(math.floor(math.log10(abs(x)))); m = x / 10**e
    return f'{num(m, nd)} × 10<tspan dy="-26" font-size="40">{e}</tspan><tspan dy="26"> </tspan>'
def ano_dec(t):
    y = int(t); d0 = datetime.datetime(y, 1, 1)
    return d0 + datetime.timedelta(days=(t - y) * (366 if y % 4 == 0 else 365))
def data(dt): return dt.strftime("%d/%m/%Y")

# ---------------------------------------------------------------- datas da história
D_LANC = T.LANC
D_PERI = ano_dec(F.T_PERI)
D_650 = ano_dec(F.t_650)
ATRASO = datetime.timedelta(days=F.ida_volta * 365.25 + F.atraso_extra_d)
LUZ = datetime.timedelta(seconds=F.luz_650)
D_CLARAO = datetime.datetime(2083, 1, 19, 3, 12)
D_ECO_LANC = D_LANC + ATRASO                # quando chega o quadro do dia do lançamento
D_QUADRO1 = datetime.datetime(2083, 2, 27, 9, 40)
D_LUZ_Q1 = D_QUADRO1 - ATRASO
D_RESP = datetime.datetime(2084, 4, 2)
VIAGEM_LUZ = datetime.timedelta(days=F.D_LY * 365.25 + (650 + 800) * F.AU / F.c / 86400)
D_RESP_CHEGA = D_RESP + VIAGEM_LUZ
D_RESP_VOLTA = D_RESP_CHEGA + VIAGEM_LUZ

# ---------------------------------------------------------------- primitivas
svg = []
html = []
def S(s): svg.append(s)
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
import cmap as _cm
_FD = os.path.join(os.path.dirname(__file__), "..", "..", "fontes")
_COB = {"lab": _cm.cmap(_FD + "/Archivo/Archivo-Variable.ttf"), "mono": _cm.cmap(_FD + "/JetBrainsMono/JetBrainsMono-Variable.ttf"),
        "serif-i": _cm.cmap(_FD + "/SourceSerif4/SourceSerif4-Italic-Variable.ttf"), "fr": _cm.cmap(_FD + "/Fraunces/Fraunces-Variable.ttf"),
        "coda": _cm.cmap(_FD + "/Fraunces/Fraunces-Italic-Variable.ttf")}
def _checa(s, cls):
    import re as _re
    base = cls.split()[0]
    vis = _re.sub(r"<[^>]+>", "", s)
    falta = {ch for ch in vis if ch.strip() and ord(ch) not in _COB.get(base, set(map(ord, vis)))}
    if falta: print("AVISO glifo ausente", base, "".join(sorted(falta)), "em:", vis[:50])
def txt(x, y, s, cls="lab", anchor="start", fill=None, extra="", raw=False):
    _checa(s, cls)
    f = f' fill="{fill}"' if fill else ""
    S(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{f} {extra}>{s if raw else esc(s)}</text>')
def line(x1, y1, x2, y2, stroke=INK3, w=2, extra=""):
    S(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}" {extra}/>')
def path(d, stroke=INK, w=2, fill="none", extra=""):
    S(f'<path d="{d}" stroke="{stroke}" stroke-width="{w}" fill="{fill}" {extra}/>')
def circ(cx, cy, r, stroke="none", w=2, fill="none", extra=""):
    S(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" stroke="{stroke}" stroke-width="{w}" fill="{fill}" {extra}/>')
def rect(x, y, w, h, fill="none", stroke="none", sw=2, extra=""):
    S(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
def box(x, y, w, inner, cls="p", extra_style=""):
    html.append(f'<div class="{cls}" style="left:{x}px;top:{y}px;width:{w}px;{extra_style}">{inner}</div>')
def pl(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

def capitulo(x, y, numeral, titulo, sub):
    """cabeçalho de capítulo: numeral romano grande + título"""
    box(x, y - 34, 1400, f'<span class="numeral">{numeral}</span>', "cap")
    box(x + 250, y + 18, 1900, f'<div class="ctit">{titulo}</div><div class="csub">{sub}</div>', "cap")

# ================================================================ CABEÇALHO
line(M, 128, W - M, 128, INK3, 2)
txt(M, 104, "DOSSIÊ PÚBLICO DA MISSÃO PUPILA  ·  LINHA FOCAL GRAVITACIONAL DO SOL  ·  COMPILADO EM 2087", "lab")
ra_s = (T.RA_A / 15 + 12) % 24
txt(W - M, 104, f"DIREÇÃO DA SONDA: AR {int(ra_s):02d}h{int((ra_s % 1) * 60):02d}m, DEC +20°  ·  OPOSTA A ARACÊ", "lab", "end")

# ================================================================ GRADE VERTICAL
YS = 1800          # números-chave
Y1 = 2200          # cap. I | II
YR_ = 3840         # régua
Y3 = 4080          # cap. III | IV
Y5 = 5660          # cap. V | VI
XR = 2620          # coluna da direita
HALF = 2130        # largura de meia página

# ================================================================ HERÓI: o anel de Einstein
CX, CY = 3480, 900
RS = 520                       # raio do disco solar (px) -> 1,4757″
Z_C = F.r_em(2083 + 18.1 / 365.25) * F.AU       # posição da sonda em 19/01/2083
B_C = math.sqrt(2 * F.rs * Z_C); TH_C = B_C / Z_C; SOL_C = F.R_SUN / Z_C
PX_ARCSEC = RS / (math.degrees(SOL_C) * 3600)
RR = RS * B_C / F.R_SUN        # raio do anel (px)
S(f'''<defs>
<radialGradient id="coroa" cx="{CX}" cy="{CY}" r="{RS*2.1}" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="{GOLD}" stop-opacity="0.55"/>
  <stop offset="{1/2.1:.4f}" stop-color="{GOLD}" stop-opacity="0.50"/>
  <stop offset="{1.12/2.1:.4f}" stop-color="{GOLD}" stop-opacity="0.16"/>
  <stop offset="{1.45/2.1:.4f}" stop-color="{GOLD}" stop-opacity="0.05"/>
  <stop offset="1" stop-color="{GOLD}" stop-opacity="0"/>
</radialGradient>
<filter id="brilho" x="-30%" y="-30%" width="160%" height="160%">
  <feGaussianBlur stdDeviation="22" result="b1"/><feGaussianBlur in="SourceGraphic" stdDeviation="6" result="b2"/>
  <feMerge><feMergeNode in="b1"/><feMergeNode in="b1"/><feMergeNode in="b2"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="brilho2" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="10" result="b1"/>
  <feMerge><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="brilhoL" filterUnits="userSpaceOnUse" x="0" y="0" width="4950" height="7000">
  <feGaussianBlur stdDeviation="9" result="b1"/>
  <feMerge><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="suave"><feGaussianBlur stdDeviation="3"/></filter>
<pattern id="hach" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="14" stroke="{INK3}" stroke-width="2" stroke-opacity="0.6"/></pattern>
<marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker>
<marker id="setaR" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker>
<marker id="setaG" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{GOLD}"/></marker>
<marker id="setaW" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
</defs>''')
RO = 720
circ(CX, CY, RO, INK3, 2)
for ang in range(0, 360, 2):
    a = math.radians(ang)
    L = 40 if ang % 30 == 0 else (22 if ang % 10 == 0 else 10)
    line(CX + RO * math.cos(a), CY + RO * math.sin(a), CX + (RO + L) * math.cos(a), CY + (RO + L) * math.sin(a), INK3 if ang % 10 == 0 else GRID, 2)
for ang in range(0, 360, 30):
    a = math.radians(ang - 90)
    txt(CX + (RO + 80) * math.cos(a), CY + (RO + 80) * math.sin(a) + 9, f"{ang}°", "mono s26", "middle", INK3)
for a in (0, 90, 180, 270):
    r = math.radians(a)
    line(CX + (RR + 60) * math.cos(r), CY + (RR + 60) * math.sin(r), CX + (RO - 10) * math.cos(r), CY + (RO - 10) * math.sin(r), INK3, 2, 'stroke-dasharray="4 10"')
circ(CX, CY, RS * 2.1, fill="url(#coroa)")
circ(CX, CY, RR, GOLD, 10, extra='opacity="0.55" filter="url(#suave)"')
circ(CX, CY, RR, RED, 9, extra='filter="url(#brilho)"')
circ(CX, CY, RR, "#FFD9D0", 2.5)
circ(CX, CY, RS, fill="#000")
circ(CX, CY, RS, "#2E2A25", 3)
txt(CX, CY - 60, "SOL", "lab s34", "middle", INK2, 'letter-spacing="12"')
txt(CX, CY - 14, "ocultado pelo coronógrafo", "mono s28", "middle", INK3)
txt(CX, CY + 62, f"visto da Pupila, a {num(Z_C/F.AU)} UA,", "serif-i s34", "middle", INK2)
txt(CX, CY + 104, "no canal H-α, em 19/01/2083", "serif-i s34", "middle", INK2)
yb = CY + RS - 120
x0 = CX - PX_ARCSEC / 2
line(x0, yb, x0 + PX_ARCSEC, yb, INK2, 3)
line(x0, yb - 14, x0, yb + 14, INK2, 3); line(x0 + PX_ARCSEC, yb - 14, x0 + PX_ARCSEC, yb + 14, INK2, 3)
txt(CX, yb + 46, "1 segundo de arco", "mono s26", "middle", INK2)
def chamada(ang, r0, xt, yt, linhas, cor=INK2, anchor="start"):
    a = math.radians(ang)
    px, py = CX + r0 * math.cos(a), CY + r0 * math.sin(a)
    path(f"M{px:.1f},{py:.1f} L{xt:.1f},{yt:.1f}", cor, 2)
    circ(px, py, 7, fill=cor)
    for i, (s, cls, c) in enumerate(linhas):
        txt(xt + (12 if anchor == "start" else -12), yt + 10 + i * 42, s, cls, anchor, c)
chamada(-40, RR + 6, 4330, 230, [("ANEL DE EINSTEIN", "lab s30", REDT),
                                 (f"raio {num(math.degrees(TH_C)*3600, 3)}″", "mono s28", INK),
                                 ("luz que roçou o Sol", "mono s28", INK2),
                                 (f"a {num(B_C/F.R_SUN, 2)} raio solar", "mono s28", INK2)], REDT)
chamada(200, RS * 1.45, 2560, 1280, [("COROA SOLAR", "lab s30", GOLDT),
                                     ("o ruído contra o qual", "mono s28", INK2),
                                     ("todo sinal é medido", "mono s28", INK2)], GOLDT, "end")
chamada(140, RS - 4, 2700, 1560, [("BORDA DO SOL", "lab s30", INK2),
                                  (f"raio {num(math.degrees(SOL_C)*3600, 3)}″", "mono s28", INK)], INK2, "end")

box(M, 148, 2400, '<div class="kicker">FICÇÃO CIENTÍFICA <i>hard</i> · 2049 → 2118</div>', "cap")
box(M - 14, 262, 2600, '<div class="titulo">PUPILA</div>', "cap")
box(M, 850, 2050, '<div class="deck">Uma sonda viaja 34 anos até o único lugar onde o Sol funciona como lente. Ia fotografar um planeta. Encontrou alguém olhando de volta.</div>', "cap")
box(M, 1220, 1960, f'''<p>A 548 unidades astronômicas do Sol — catorze vezes a distância de Plutão — começa uma linha invisível. Ali se cruzam os raios de luz que passaram rente ao disco solar, curvados pela gravidade. Quem se põe nessa linha ganha um telescópio do tamanho do Sol.</p>
<p>Em 14 de março de 2049, uma vela de 88 metros partiu de Alcântara para ocupar esse lugar, apontada para <b>Aracê</b>, uma estrela anã a 17 anos-luz cujo planeta tem oxigênio no ar. Chegou em novembro de 2082. Dois meses depois, no fundo da linha vermelha do hidrogênio, alguém estava transmitindo.</p>''', "p")

# ================================================================ NÚMEROS-CHAVE
line(M, YS - 30, W - M, YS - 30, INK3, 2)
stats = [
    (num4(F.z_min / F.AU), "UA", "onde o foco do Sol começa", "a luz que roça o Sol cruza o eixo"),
    ("20", "UA/ano", "velocidade de cruzeiro", f"{num(F.v_inf/1e3,1)} km/s · {num(F.v_inf/F.V1,1)}× a Voyager 1"),
    ("17", "anos-luz", "até Aracê", f"{num(F.d/F.AU/1e6, 3)} milhão de UA"),
    ("1", "mW", "potência do transmissor deles", "a de um apontador laser"),
    ("34", "anos", "atraso do espelho", "2 × 17 anos-luz, ida e volta"),
]
cw = (W - 2 * M) / 5
for i, (n, u, l1, l2) in enumerate(stats):
    x = M + i * cw
    cor = REDT if i in (3, 4) else INK
    box(x + (0 if i == 0 else 20), YS, cw - 50, f'<div class="big" style="color:{cor}">{n}<span class="bigu">{u}</span></div><div class="statl">{l1}</div><div class="stats">{l2}</div>', "cap")
    if i: line(x - 10, YS + 10, x - 10, YS + 300, GRID, 2)
line(M, YS + 330, W - M, YS + 330, INK3, 2)

# ================================================================ CAP. I — A LENTE
capitulo(M, Y1, "I", "A lente", "a gravidade do Sol como objetiva")
box(M, Y1 + 250, HALF, f'''<p>A gravidade curva a luz. Um raio que roça o Sol é desviado {num(math.degrees(F.defl_limbo)*3600, 2)} segundo de arco — tão pouco que os raios só se encontram a {num4(F.z_min/F.AU)} UA. Raios que passam mais longe convergem mais adiante: o foco não é um ponto, é uma semirreta que segue para sempre. A sonda não precisa parar; basta estar na linha. Lá, a luz de um ponto distante chega como um anel em volta do Sol. O ganho é colossal, mas o foco é estreito: {num(2*F.psf_zero*100, 1)} cm. Um espelho de 1 metro, nessa linha, coleta tanto quanto um de {num(F.D_equiv/1e3)} km sem a lente.</p>''', "p")
SX, SY = M + 150, Y1 + 880
RSUN = 110
ZPX = (M + HALF - 60 - SX) / 1000
def zx(zau): return SX + zau * ZPX
for bf, cor, w in ((1.0, GOLD, 2.5), (1.2, GOLD, 2.5), (1.33, GOLD, 2.5), (1.0893, RED, 5)):
    zf = F.z_min / F.AU * bf**2
    for sgn in (1, -1):
        yb_ = SY - sgn * RSUN * bf
        line(M, yb_, SX, yb_, cor, w)
        xf = zx(zf); x_end = zx(1000)
        y_end = yb_ + (SY - yb_) * (x_end - SX) / (xf - SX)
        line(SX, yb_, x_end, y_end, cor, w)
circ(SX, SY, RSUN, GOLD, 3, fill="#1E1A12")
txt(SX, SY + 10, "SOL", "lab s26", "middle", GOLDT)
rect(SX + RSUN + 10, SY - 6, zx(F.z_min / F.AU) - SX - RSUN - 10, 12, fill="url(#hach)")
line(zx(F.z_min / F.AU), SY, zx(1000) + 30, SY, GOLD, 9)
AXY = SY + 250
line(zx(0), AXY, zx(1000), AXY, INK3, 2)
for zt in range(0, 1001, 50):
    line(zx(zt), AXY, zx(zt), AXY + (22 if zt % 500 == 0 else (14 if zt % 100 == 0 else 7)), INK3, 2)
for zt in (0, 500, 1000):
    txt(zx(zt), AXY + 60, f"{num4(zt)} UA", "mono s26", "middle", INK2)
for zau, rot in ((39.5, "Plutão, 40 UA"), (173, "Voyager 1 em 2026, 173 UA")):
    line(zx(zau), AXY - 70, zx(zau), AXY, INK2, 2)
    txt(zx(zau) + 10, AXY - 46, rot, "mono s26", "start", INK2)
xz = zx(F.z_min / F.AU)
line(xz, SY + 16, xz, AXY, GOLD, 2, 'stroke-dasharray="6 6"')
txt(xz - 12, AXY - 20, f"{num(F.z_min/F.AU, 1)} UA", "mono s26", "end", GOLDT)
xp = zx(650)
line(xp, SY + 20, xp, AXY, RED, 2, 'stroke-dasharray="6 6"')
txt(xp + 12, AXY - 20, "650 UA", "mono s26", "start", REDT)
circ(xp, SY, 16, fill=RED, extra='filter="url(#brilho2)"')
line(xp, SY - 26, xp, SY - 220, RED, 2)
txt(xp + 14, SY - 196, "PUPILA", "lab s30", "start", REDT)
txt(M, SY - RSUN * 1.33 - 26, "luz de Aracê →", "serif-i s30", "start", GOLDT)
txt(SX + RSUN + 30, SY + 52, "sombra: nenhum raio se cruza aqui", "mono s26 halo", "start", INK2)
txt(zx(1000) + 30, SY + 52, "linha focal →", "serif-i s30 halo", "end", GOLDT)
txt(zx(1000) + 30, SY - 196, "vertical exagerada ~10.000×", "mono s26", "end", INK3)

fichas = [
    ("DEFLEXÃO NO LIMBO", "α = 4GM/c²b", f"{num(math.degrees(F.defl_limbo)*3600, 2)}″"),
    ("FOCO MÍNIMO", "z = b²c²/4GM", f"{num(F.z_min/F.AU, 1)} UA"),
    ("GANHO NO EIXO, H-ALFA", "μ₀ = 4π²r_s/λ", sci(F.mu0, 1)),
    ("ESPELHO EQUIVALENTE", f"2π·a·b = {sci(F.A_eff, 1)} m²", f"{num(F.D_equiv/1e3)} km"),
]
FY = Y1 + 1260
fw = HALF / 4
for i, (t1, eq, v) in enumerate(fichas):
    x = M + i * fw
    rect(x, FY, fw - 20, 240, PAPER, GRID, 2)
    txt(x + 22, FY + 48, t1, "lab s26", "start", INK2)
    txt(x + 22, FY + 112, eq, "mono s30", "start", INK)
    txt(x + 22, FY + 200, v, "fr s64", "start", REDT if i == 3 else INK, raw=True)

# ================================================================ CAP. II — A VIAGEM
capitulo(XR, Y1, "II", "A viagem", "cair no Sol para escapar dele")
box(XR, Y1 + 250, HALF, f'''<p>Para chegar lá numa vida humana, a Pupila primeiro cai em direção ao Sol. A vela freia, abre mão da velocidade orbital da Terra e mergulha até 0,1 UA, onde a luz é cem vezes mais intensa que aqui. No periélio, a {num(F.v_p/1e3)} km/s, vira-se de frente para o Sol e é arremessada para fora. Depois disso, mais nada: 32 anos de inércia.</p>''', "p")
GX0, GX1 = XR + 110, W - M - 10
GY0, GY1 = Y1 + 600, Y1 + 1060
T0, T1 = 2049.0, 2085.0
LR0, LR1 = math.log10(0.05), math.log10(1000)
def gx(t): return GX0 + (t - T0) / (T1 - T0) * (GX1 - GX0)
def gy(r): return GY1 - (math.log10(r) - LR0) / (LR1 - LR0) * (GY1 - GY0)
for r in (0.1, 1, 10, 100, 1000):
    line(GX0, gy(r), GX1, gy(r), GRID, 2)
    txt(GX0 - 14, gy(r) + 9, num(r, 1 if r < 1 else 0), "mono s26", "end", INK2)
txt(GX0 - 14, GY0 - 40, "UA", "mono s26", "end", INK2)
for t in range(2050, 2086, 5):
    line(gx(t), GY1, gx(t), GY1 + 14, INK3, 2)
    txt(gx(t), GY1 + 48, str(t), "mono s26", "middle", INK2)
line(GX0, GY1, GX1, GY1, INK3, 2)
line(GX0, gy(F.z_min / F.AU), GX1, gy(F.z_min / F.AU), GOLD, 2, 'stroke-dasharray="4 8"')
line(GX0, gy(650), GX1, gy(650), RED, 2, 'stroke-dasharray="4 8"')
v1 = [(gx(t), gy(F.r_v1(t))) for t in [T0 + i * 0.5 for i in range(int((T1 - T0) / 0.5) + 1)]]
path(pl(v1), INK2, 3, extra='stroke-dasharray="10 10"')
txt(gx(2084.5), gy(F.r_v1(2084.5)) + 44, "Voyager 1, 3,6 UA/ano", "mono s26", "end", INK2)
pts = []
NPRE = 60
for i in range(NPRE + 1):
    t = F.T_LANC + (F.T_PERI - F.T_LANC) * i / NPRE
    f = i / NPRE
    r = 10 ** (-(f ** 1.6)) * (1 + 0.06 * math.sin(f * 18) * (1 - f))
    pts.append((gx(t), gy(r)))
t = F.T_PERI
while t < T1:
    t += 0.05
    r = F.r_em(t)
    if r: pts.append((gx(t), gy(r)))
path(pl(pts), RED, 6)
MES = ['', 'jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']
marcos = [
    (F.T_LANC, 1.0, "lançamento, 14/03/2049", (22, -22), "start"),
    (F.T_PERI, 0.1, f"periélio · 0,1 UA · {num(F.v_p/1e3)} km/s", (26, 10), "start"),
    (F.ano_em(30), 30, "Netuno", (-18, -18), "end"),
    (F.ano_em(122), 122, "heliopausa", (16, 40), "start"),
    (F.t_v1, F.r_em(F.t_v1), f"passa a Voyager 1, {F.t_v1:.0f}", (0, 46), "middle"),
    (F.t_548, F.z_min / F.AU, f"foco ({num4(F.z_min/F.AU)} UA), {F.t_548:.0f}", (-20, 46), "end"),
    (F.t_650, 650, f"650 UA, {MES[D_650.month]}/{D_650.year}", (10, -30), "end"),
]
for t, r, rot, (dx, dy), an in marcos:
    circ(gx(t), gy(r), 11, BG, 4, fill=RED if r == 650 else INK)
    txt(gx(t) + dx, gy(r) + dy, rot, "mono s26 halo", an, REDT if r == 650 else INK)

VY = Y1 + 1170
SCALE = 3.6
L = F.L_vela * SCALE
vx, vy = XR, VY
rect(vx, vy, L, L, "#1B1A17", GOLD, 3)
for k in (0.25, 0.5, 0.75):
    line(vx + L * k, vy, vx + L * k, vy + L, GOLD, 1, 'opacity="0.35"')
line(vx, vy, vx + L, vy + L, GOLD, 2, 'opacity="0.6"'); line(vx + L, vy, vx, vy + L, GOLD, 2, 'opacity="0.6"')
circ(vx + L / 2, vy + L / 2, 9, fill=INK)
fx, fy = vx + (L - 105 * SCALE) / 2, vy + (L - 68 * SCALE) / 2
rect(fx, fy, 105 * SCALE, 68 * SCALE, "none", INK2, 2, 'stroke-dasharray="8 8"')
txt(vx, vy + L + 40, f"vela de {num(F.L_vela, 1)} m de lado", "mono s26", "start", GOLDT)
txt(vx, vy + L + 76, "tracejado: campo de futebol", "mono s26", "start", INK2)
spec = [
    ("massa total, com a vela", f"{num(F.M_SONDA)} kg"),
    ("área da vela", f"{num(F.A_vela)} m²"),
    ("carga por área", f"{num(F.sig, 2)} g/m²"),
    ("pressão de luz ÷ gravidade (β)", num(F.BETA, 2)),
    ("luz no periélio", f"{num(F.fluxo_peri/1e3)} kW/m²"),
    ("temperatura da vela no periélio", f"~{num(round(F.T_vela, -1))} K"),
    ("velocidade final", f"{num(F.v_inf/1e3, 1)} km/s"),
    ("atraso do sinal a 650 UA", "3 d 18 h"),
]
sx0 = vx + L + 90
for i, (k, v) in enumerate(spec):
    yy = VY + 30 + i * 46
    txt(sx0, yy, k, "mono s28", "start", INK2)
    txt(W - M, yy, v, "mono s28", "end", INK)
    line(sx0, yy + 16, W - M, yy + 16, GRID, 1.5)

# ================================================================ RÉGUA LOGARÍTMICA
line(M, YR_ - 60, W - M, YR_ - 60, INK3, 2)
txt(M, YR_ + 6, "A RÉGUA DA VIAGEM", "lab s30", "start", INK)
txt(M, YR_ + 46, "distância ao Sol, escala logarítmica", "mono s26", "start", INK2)
RX0, RX1 = 1120, W - M - 60
L0, L1 = math.log10(0.1), math.log10(2e6)
def rx(au): return RX0 + (math.log10(au) - L0) / (L1 - L0) * (RX1 - RX0)
ry = YR_ + 10
line(RX0, ry, RX1, ry, INK3, 3)
for e in range(-1, 7):
    line(rx(10**e), ry - 12, rx(10**e), ry + 12, INK3, 2)
    lab = {-1: "0,1", 0: "1", 1: "10", 2: "100", 3: "1.000", 4: "10 mil", 5: "100 mil", 6: "1 milhão de UA"}[e]
    txt(rx(10**e), ry + 50, lab, "mono s26", "middle", INK2)
rect(rx(0.1), ry - 5, rx(650) - rx(0.1), 10, RED)
for au, rot, cor in ((0.1, "periélio", INK), (1, "Terra", INK), (30, "Netuno", INK),
                     (122, "heliopausa", INK), (650, "Pupila", REDT), (F.d / F.AU, "Aracê", GOLDT)):
    circ(rx(au), ry, 9 if au != F.d / F.AU else 16, fill=cor)
    txt(rx(au), ry - 30, rot, "lab s28", "middle", cor)
txt(rx(2000), ry - 30, "nuvem de Oort →", "lab s28", "start", INK2)
txt(rx(650), ry + 96, f"650 UA = {num(650/(F.d/F.AU)*100, 2)}% do caminho até Aracê", "serif-i s30", "middle", REDT)

# ================================================================ CAP. III — O CLARÃO
line(M, Y3 - 60, W - M, Y3 - 60, INK3, 2)
capitulo(M, Y3, "III", "O clarão", "um pico onde não devia haver nada")
log = [
    (data(D_650), "A Pupila cruza 650 UA. Abre o coronógrafo e mira Aracê para calibrar."),
    ("19/01/2083 03:12", "Varredura de calibração: atravessa a imagem de Aracê (631 km) a 3 m/s. No canal H-α, um pico de 0,33 s."),
    ("22/01/2083 21:18", "O dado chega à Terra, 3 dias e 18 horas depois."),
    ("31/01/2083", "Segunda passagem, mesmo ponto: o pico se repete. O brilho cai como 1/ρ em volta da linha."),
    ("08/02/2083", "Espectro: 656,4614 nm, largura não resolvida. Não acompanha o Doppler de Aracê."),
    ("16/02/2083", "Pupila estacionada sobre a linha, a ±0,5 m. O sinal pulsa."),
]
yl = Y3 + 290
for d_, s_ in log:
    box(M, yl, 1040, f'<div class="logd">{d_}</div><div class="logt">{s_}</div>', "logbox")
    yl += 82 + 39 * math.ceil(len(s_) / 60)
box(M, yl + 20, 1060, '<div class="quote">“Achei que fosse um raio cósmico. Raio cósmico não volta no mesmo lugar.”</div><div class="quem">— Tomás Arakaki, espectroscopia, nascido dois anos depois do lançamento</div>', "cap")

PX0, PX1 = 1420, M + HALF
PY0, PY1 = Y3 + 330, Y3 + 680
L_A, L_B = 656.30, 656.60
def px_(l): return PX0 + (l - L_A) / (L_B - L_A) * (PX1 - PX0)
def py_(v): return PY1 - v / 1.25 * (PY1 - PY0)
txt(PX0 - 70, Y3 + 250, "ESPECTRO DE ARACÊ EM TORNO DE H-ALFA", "lab s28", "start", INK)
for v in (0, 0.5, 1.0):
    line(PX0, py_(v), PX1, py_(v), GRID, 2)
    txt(PX0 - 12, py_(v) + 9, num(v, 1), "mono s26", "end", INK2)
pts = []
for i in range(301):
    l = L_A + (L_B - L_A) * i / 300
    dl = (l - F.lam_linha_estrela * 1e9) * 1e-9
    pts.append((px_(l), py_(F.perfil_halfa(dl))))
path(pl(pts), GOLD, 4)
xs = px_(F.LAM * 1e9)
line(xs, py_(F.resid), xs, PY0 - 50, RED, 5, 'marker-end="url(#setaR)" filter="url(#brilhoL)"')
txt(xs + 18, PY0 - 22, f"sinal: {sci(F.contraste_pico, 1)} ×", "mono s26", "start", REDT)
txt(xs + 18, PY0 + 12, "a estrela no mesmo canal", "mono s26", "start", REDT)
xl = px_(F.lam_linha_estrela * 1e9)
line(xl, py_(0.30) + 10, xl, PY1, GOLD, 2, 'stroke-dasharray="5 6"')
for l in (656.3, 656.4, 656.5, 656.6):
    line(px_(l), PY1, px_(l), PY1 + 12, INK3, 2)
    txt(px_(l), PY1 + 44, num(l, 1), "mono s26", "middle", INK2)
txt(PX1, PY1 + 82, "nm, no vácuo", "mono s26", "end", INK2)
txt(xl - 14, PY1 - 56, "H-α de Aracê", "mono s26", "end", GOLDT)
txt(xl - 14, PY1 - 22, "(vem a 12 km/s)", "mono s26", "end", GOLDT)
box(PX0 - 70, PY1 + 110, HALF - (PX0 - 70 - M), 'O pico cai em 656,4614 nm: o H-α <i>em repouso no referencial do Sol</i>, já descontada a velocidade da sonda. Um sinal de lá herdaria o Doppler de Aracê. Este foi corrigido — para nós.', "nota")

CY0, CY1 = Y3 + 1050, Y3 + 1400
CX0_, CX1_ = 1420, M + HALF
LX0, LX1 = -1, 6
LY0, LY1 = -2, 6
def cx_(r): return CX0_ + (math.log10(r) - LX0) / (LX1 - LX0) * (CX1_ - CX0_)
def cy_(v): return CY1 - (math.log10(v) - LY0) / (LY1 - LY0) * (CY1 - CY0)
txt(PX0 - 70, CY0 - 50, "SINAL ÷ ESTRELA × DISTÂNCIA À LINHA", "lab s28", "start", INK)
for e in range(LY0, LY1 + 1, 2):
    line(CX0_, cy_(10**e), CX1_, cy_(10**e), GRID, 2)
    txt(CX0_ - 12, cy_(10**e) + 9, f"10{str(e).translate(SUP)}" if e >= 0 else "0,01", "mono s26", "end", INK2)
for e, lab in ((-1, "10 cm"), (0, "1 m"), (1, ""), (2, ""), (3, "1 km"), (4, ""), (5, "100 km"), (6, "")):
    line(cx_(10**e), CY1, cx_(10**e), CY1 + 12, INK3, 2)
    if lab: txt(cx_(10**e), CY1 + 44, lab, "mono s26", "middle", INK2)
star = [(cx_(10**(LX0 + i * 0.05)), cy_(1.0 if 10**(LX0 + i * 0.05) < F.img_estrela else 0.01)) for i in range(141)]
path(pl(star), GOLD, 4)
sig = []
for i in range(141):
    r = 10**(LX0 + i * 0.05)
    v = F.contraste_pico / math.sqrt(1 + (2 * r / F.a)**2)
    sig.append((cx_(r), cy_(max(v, 0.011))))
path(pl(sig), RED, 5)
txt(cx_(20), cy_(F.contraste_pico * 0.25 / 20) - 26, "cai como 1/ρ", "mono s26", "start", REDT)
xi = cx_(F.rho_igual)
circ(xi, cy_(1), 9, fill=INK)
txt(xi, cy_(1) - 26, f"{num(F.rho_igual/1e3)} km", "mono s26", "middle", INK)
txt(cx_(0.13), cy_(1) - 22, "estrela", "mono s26", "start", GOLDT)
txt(cx_(F.img_estrela) + 10, cy_(0.01) - 18, "borda", "mono s26", "start", GOLDT)

# ================================================================ CAP. IV — O OUTRO LADO
capitulo(XR, Y3, "IV", "O outro lado", "a conta só fecha com duas lentes")
box(XR, Y3 + 250, HALF, f'''<p>Brilho que cai como 1/ρ em volta de uma linha é a assinatura de luz focalizada pelo Sol, vinda de um ponto exatamente atrás de Aracê. Produzir aqui {sci(F.fotons_pico, 1)} fótons por segundo exigiria {num(F.P_sem_lente/1e15)} petawatts — ou 1 miliwatt, se houver uma segunda lente. Alguém pôs um transmissor na linha focal de Aracê: usa a estrela como antena, apontada para o Sol.</p>''', "p")
DY = Y3 + 700
xa_t, xa, xs_, xp_ = XR + 30, XR + 560, W - M - 560, W - M - 30
rA, rS = 62, 70
gap0, gap1 = xa + 250, xs_ - 250
for sgn in (1, -1):
    yA = DY - sgn * rA * 1.44
    yS = DY - sgn * rS * 1.09
    path(f"M{xa_t},{DY} L{xa},{yA:.1f} L{gap0},{yA:.1f}", RED, 4)
    path(f"M{gap1},{yS:.1f} L{xs_},{yS:.1f} L{xp_},{DY}", RED, 4)
    path(f"M{gap0},{yA:.1f} C{(gap0+gap1)/2},{yA:.1f} {(gap0+gap1)/2},{yS:.1f} {gap1},{yS:.1f}", RED, 4, extra='stroke-dasharray="3 14" opacity="0.8"')
line(xa_t, DY, xp_, DY, INK3, 2, 'stroke-dasharray="2 8"')
circ(xa, DY, rA, GOLD, 3, fill="#1E1A12"); circ(xs_, DY, rS, GOLD, 3, fill="#1E1A12")
circ(xa_t, DY, 14, fill=RED, extra='filter="url(#brilho2)"'); circ(xp_, DY, 14, fill=INK)
txt(xa, DY + 10, "ARACÊ", "lab s24", "middle", GOLDT)
txt(xs_, DY + 10, "SOL", "lab s26", "middle", GOLDT)
txt(xa_t - 10, DY - 150, "TRANSMISSOR", "lab s28", "start", REDT)
txt(xa_t - 10, DY - 114, "na linha focal de Aracê", "mono s26", "start", INK2)
txt(xp_ + 10, DY - 150, "PUPILA", "lab s28", "end", INK)
txt(xp_ + 10, DY - 114, "na linha focal do Sol", "mono s26", "end", INK2)
txt((xa_t + xa) / 2, DY + 150, "≥ 385 UA; supomos 800", "mono s26", "middle", INK2)
txt((xs_ + xp_) / 2, DY + 150, "650 UA", "mono s26", "middle", INK2)
txt((gap0 + gap1) / 2, DY - 40, "17 anos-luz", "fr s56", "middle", INK)
txt((gap0 + gap1) / 2, DY + 60, "fora de escala", "mono s26", "middle", INK3)
BY = DY + 200
rect(XR, BY, HALF, 400, PAPER, GRID, 2)
txt(XR + 36, BY + 58, "ORÇAMENTO DO ENLACE", "lab s28", "start", INK)
eqs = [
    ("Pr = Pt · (2π·a·b_A)·(2π·a·b_S) / (λ·d)²", INK),
    (f"2π·a·b no Sol, a 650 UA ...... {sci(F.A_eff, 2)} m²", INK2),
    (f"2π·a·b em Aracê, a 800 UA ... {sci(F.A_effA, 2)} m²", INK2),
    (f"medido: {sci(F.fotons_pico, 1)} fótons/s = {num(F.P_R*1e6, 2)} µW", INK2),
    (f"→ Pt ≈ {num(F.P_T*1e3)} mW.  Sem lentes: {sci(F.P_sem_lente, 0)} W", REDT),
]
for i, (s_, c_) in enumerate(eqs):
    txt(XR + 36, BY + 118 + i * 52, s_, "mono s30", "start", c_)
txt(XR + 36, BY + 372, "a = 0,5 m nas duas pontas (suposição) · λ = 656,46 nm · d = 17,0 anos-luz", "mono s26", "start", INK3)
box(XR, BY + 440, HALF, f'''<p>Por que ninguém ouviu antes? O feixe mira o Sol, não a Terra. Na órbita terrestre, a 1 UA do eixo, ele é {num(1/F.frac_terra/1e9, 1)} bilhões de vezes mais fraco: um telescópio de 10 m receberia um fóton a cada {num(F.dias_por_foton, 1)} dias, perdido na luz de Aracê. Só se ouve da linha.</p>''', "p")

# ================================================================ CAP. V — O ESPELHO
line(M, Y5 - 60, W - M, Y5 - 60, INK3, 2)
capitulo(M, Y5, "V", "O espelho", "o que o sinal carrega")
linhas_lanc = T.render_terra(D_LANC, 128)
frame_lanc = T.uri(linhas_lanc, 128)
FS = 768
fx_, fy_ = M, Y5 + 250
S(f'<image href="{frame_lanc}" x="{fx_}" y="{fy_}" width="{FS}" height="{FS}" style="image-rendering:pixelated"/>')
rect(fx_ - 2, fy_ - 2, FS + 4, FS + 4, "none", INK3, 2)
for i in range(0, 129, 16):
    line(fx_ + i * FS / 128, fy_ - 16, fx_ + i * FS / 128, fy_ - 4, INK3, 2)
txt(fx_, fy_ + FS + 44, f"RECEBIDO EM {data(D_ECO_LANC)}", "lab s28", "start", REDT)
txt(fx_, fy_ + FS + 82, "luz de 14/03/2049, 12h UTC", "mono s26", "start", INK)
txt(fx_ + FS, fy_ + FS + 44, f"128 × 128 px", "mono s26", "end", INK2)
txt(fx_ + FS, fy_ + FS + 82, f"{num(F.km_pix)} km por pixel", "mono s26", "end", INK2)
CR = fx_ + FS + 70
box(CR, Y5 + 250, M + HALF - CR, f'''<p>O sinal vem em blocos de uma hora, {num(F.bits_quadro)} bits cada. Arrumados em 128 × 128 pixels de 8 bits, formam um disco com nuvens e uma costa. É a Terra.</p>
<p>A luz que eles captaram saiu daqui; o retrato fez o caminho de volta. Chega a Terra de 34 anos e 13 dias atrás, girando, quadro a quadro. Em {data(D_ECO_LANC)}, o sinal mostrou o dia em que a Pupila partiu.</p>''', "p p36")
# o trem de pulsos: bits reais da linha 64 do quadro
PY_ = Y5 + 610
txt(CR, PY_, "COMO SE LÊ: LINHA 64 DO QUADRO, PIXELS 40 A 51", "lab s26", "start", INK)
bits = "".join(f"{v:08b}" for v in linhas_lanc[64][40:52])
bw = (M + HALF - CR) / len(bits)
for i, bch in enumerate(bits):
    if bch == "1": rect(CR + i * bw, PY_ + 24, bw - 1.5, 50, RED)
line(CR, PY_ + 74, M + HALF, PY_ + 74, INK3, 2)
for k in range(12):
    txt(CR + (k * 8 + 4) * bw, PY_ + 110, str(linhas_lanc[64][40 + k]), "mono s24", "middle", INK2)
QS = 140
TY = Y5 + 860
txt(CR, TY - 20, "14/03/2049 VISTO DE ARACÊ, A CADA 3 h (UTC)", "lab s26", "start", INK)
qgap = (M + HALF - CR - 8 * QS) / 7
for k in range(8):
    dt = D_LANC.replace(hour=0) + datetime.timedelta(hours=3 * k)
    u = T.uri(T.render_terra(dt, 64), 64)
    qx = CR + k * (QS + qgap)
    S(f'<image href="{u}" x="{qx:.1f}" y="{TY}" width="{QS}" height="{QS}" style="image-rendering:pixelated"/>')
    if dt.hour == 12: rect(qx - 3, TY - 3, QS + 6, QS + 6, "none", RED, 3)
    txt(qx + QS / 2, TY + QS + 36, f"{dt.hour:02d}h", "mono s26", "middle", REDT if dt.hour == 12 else INK2)
box(CR, TY + 215, M + HALF - CR, '<div class="quote q48">“Eu conheço essa costa. Eu estava lá embaixo.”</div><div class="quem">— Helena Duarte, navegação; 34 anos no lançamento, 68 na recepção</div>', "cap")

# ================================================================ CAP. VI — A RESPOSTA
capitulo(XR, Y5, "VI", "A resposta", "o que sabemos deles, e o que mandamos")
ret = [
    ("telescópios na retina", num(F.n_pix_disco)),
    ("espaçados de", f"{num(F.passo_retina)} m"),
    ("imagem da Terra", f"{num(2*F.img_terra/1e3, 1)} km"),
    ("seguida a", f"{num(F.v_img_terra)} m/s"),
]
TW6 = 1700
box(XR, Y5 + 250, TW6, f'''<p>Para filmar a Terra a cada hora, eles precisam de um telescópio por pixel: uma retina de espelhos em formação. Da Pupila, 2 W chegam lá como {num(F.P_resp_chega*1e3, 1)} mW; da Terra, com o mesmo espelho, seriam {num(F.P_terra_equiv/1e9)} GW. Em 2 de abril de 2084, a sonda devolveu o primeiro quadro, como eco. Em 2086, mandou o que vê deles. Se responderem na hora, saberemos em 2118. Helena terá 103 anos.</p>''', "p")
PS = 300
plx, ply = W - M - PS, Y5 + 255
S(f'<image href="{T.uri(T.render_planeta(32), 32)}" x="{plx}" y="{ply}" width="{PS}" height="{PS}" style="image-rendering:pixelated"/>')
rect(plx - 2, ply - 2, PS + 4, PS + 4, "none", INK3, 2)
txt(W - M, ply + PS + 42, "ARACÊ b, VISTO DA PUPILA, 2086", "lab s26", "end", GOLDT)
txt(W - M, ply + PS + 78, f"32 × 32 px · {num(2*F.R_PL/1e3/32, -1) if False else num(round(2*F.R_PL/1e3/32, -1))} km por pixel", "mono s26", "end", INK2)
RTY = Y5 + 520
rw = TW6 / 4
for i, (k, v) in enumerate(ret):
    x = XR + i * rw
    txt(x, RTY + 56, v, "fr s64", "start", INK)
    box(x, RTY + 76, rw - 30, k, "minil")
TX0, TX1 = XR + 250, W - M - 30
TA, TB = 2046, 2121
PXY = (TX1 - TX0) / (TB - TA)
YB = Y5 + 1185
YT = YB - 17 * PXY
def tx(t): return TX0 + (t - TA) * PXY
rect(TX0, YT, TX1 - TX0, YB - YT, PAPER)
line(TX0, YB, TX1, YB, GOLD, 3); line(TX0, YT, TX1, YT, GOLD, 3)
txt(TX0 - 16, YB + 9, "SOL", "lab s26", "end", GOLDT)
txt(TX0 - 16, YT + 9, "ARACÊ", "lab s26", "end", GOLDT)
txt(TX0 - 16, (YB + YT) / 2 + 9, "17 a.-l.", "mono s26", "end", INK3)
for t in range(2050, 2121, 10):
    line(tx(t), YB, tx(t), YB + 12, INK3, 2)
    txt(tx(t), YB + 44, str(t), "mono s26", "middle", INK2)
tL = 2049 + 72.5 / 365.25
tA1 = tL + 17.0
tP = tA1 + 17.0 + 13 / 365.25
tR = 2084 + 92 / 365.25
tA2 = tR + 17.0
tV = tA2 + 17.0
line(tx(tL), YB, tx(tA1), YT, GOLD, 5, 'marker-end="url(#setaG)"')
line(tx(tA1), YT, tx(tP), YB, RED, 6, 'marker-end="url(#setaR)"')
line(tx(tR), YB, tx(tA2), YT, INK, 5, 'marker-end="url(#setaW)"')
line(tx(tA2), YT, tx(tV), YB, RED, 4, 'stroke-dasharray="14 12" marker-end="url(#setaR)"')
txt(tx(tV) + 24, YB - 14, "?", "fr s56", "start", REDT)
for t, y, rot, an, dy in ((tL, YB, "", "middle", -22), (tA1, YT, "2066 · eles nos veem", "middle", -22),
                          (tP, YB, "", "middle", -22), (tA2, YT, "2101 · o eco chega", "middle", -22),
                          (tV, YB, "", "middle", -22)):
    circ(tx(t), y, 11, BG, 4, fill=INK)
    if rot: txt(tx(t), y + dy, rot, "lab s26", an, INK)
txt(tx(2053), (YB + YT) / 2 + 60, "luz da Terra", "serif-i s30 halo", "end", GOLDT)
txt(tx(2075.3), (YB + YT) / 2 + 60, "o retrato", "serif-i s30 halo", "end", REDT)
txt(tx(2092.2), (YB + YT) / 2 + 60, "o eco", "serif-i s30 halo", "start", INK)
txt(tx(2115), (YB + YT) / 2 + 60, "a resposta", "serif-i s30 halo", "start", REDT)
xm = (tx(tA1) + tx(tA2)) / 2
txt(xm, YT + 70, "Em 2101, eles saberão", "coda", "middle")
txt(xm, YT + 122, "que alguém olhou de volta.", "coda", "middle")
txt(TX1, YT - 60, "TEMPO →   ·   LUZ = DIAGONAL A 45°", "lab s24", "end", INK3)

# ================================================================ NOTAS
NY = 6955
txt(M, NY, "Notas de rigor — Aracê, Aracê b e as pessoas são fictícios. Constantes SI; lentes ideais, sem a turbulência da coroa; ganho médio num espelho de raio a = 2b/a. Vela de β = 0,6 é extrapolação (hoje: ~10 g/m²). Contas em out/src/fisica.py; suposições em out/notas.md.", "mono s26", "start", INK2)

# ================================================================ MONTAGEM
FONTES = {
    "Fraunces": ("Fraunces/Fraunces-Variable.ttf", "100 900", "normal"),
    "FrauncesI": ("Fraunces/Fraunces-Italic-Variable.ttf", "100 900", "normal"),
    "Source Serif 4": ("SourceSerif4/SourceSerif4-Variable.ttf", "200 900", "normal"),
    "Source Serif 4 I": ("SourceSerif4/SourceSerif4-Italic-Variable.ttf", "200 900", "normal"),
    "JetBrains Mono": ("JetBrainsMono/JetBrainsMono-Variable.ttf", "100 800", "normal"),
    "Archivo": ("Archivo/Archivo-Variable.ttf", "100 900", "normal"),
}
ff = "\n".join(f'@font-face{{font-family:"{n}";src:url("../fontes/{p}") format("truetype");font-weight:{w};font-style:{s};font-stretch:62% 125%;}}' for n, (p, w, s) in FONTES.items())
css = f"""
{ff}
html,body{{margin:0;padding:0;background:{BG};}}
body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;color:{INK};}}
svg.base{{position:absolute;left:0;top:0;}}
.p,.cap,.logbox,.nota{{position:absolute;}}
.p{{font-family:"Source Serif 4";font-size:38px;line-height:1.45;color:{INK};font-variation-settings:"opsz" 20;}}
.p p{{margin:0 0 24px 0;}}
.p b{{color:{GOLDT};font-weight:600;}}
.lede{{font-size:40px;}}
.kicker{{font-family:"Archivo";font-stretch:80%;font-weight:600;font-size:36px;letter-spacing:.14em;color:{REDT};}}
.kicker i{{font-family:"Source Serif 4 I";font-style:normal;letter-spacing:0;font-weight:500;font-size:40px;}}
.titulo{{font-family:"Fraunces";font-weight:280;font-size:520px;line-height:1;letter-spacing:.02em;color:{INK};font-variation-settings:"opsz" 144,"SOFT" 0,"WONK" 0;}}
.deck{{font-family:"FrauncesI";font-weight:340;font-size:84px;line-height:1.12;color:{INK};font-variation-settings:"opsz" 96,"SOFT" 60;}}
.numeral{{font-family:"Fraunces";font-weight:200;font-size:240px;line-height:1;color:{REDT};font-variation-settings:"opsz" 144;}}
.ctit{{font-family:"Fraunces";font-weight:420;font-size:120px;line-height:1.05;color:{INK};font-variation-settings:"opsz" 144,"SOFT" 30;}}
.csub{{font-family:"Archivo";font-stretch:80%;font-weight:500;font-size:32px;letter-spacing:.14em;text-transform:uppercase;color:{INK2};margin-top:14px;}}
.big{{font-family:"Fraunces";font-weight:300;font-size:200px;line-height:1;font-variation-settings:"opsz" 144;}}
.bigu{{font-family:"Archivo";font-stretch:80%;font-weight:500;font-size:48px;letter-spacing:.06em;margin-left:18px;color:{INK2};}}
.statl{{font-family:"Archivo";font-stretch:80%;font-weight:600;font-size:32px;letter-spacing:.1em;text-transform:uppercase;color:{INK};margin-top:22px;}}
.stats{{font-family:"JetBrains Mono";font-size:28px;color:{INK2};margin-top:8px;}}
.logd{{font-family:"JetBrains Mono";font-weight:700;font-size:28px;color:{REDT};}}
.logt{{font-family:"JetBrains Mono";font-size:28px;line-height:1.38;color:{INK};margin-top:4px;}}
.quote{{font-family:"FrauncesI";font-weight:360;font-size:56px;line-height:1.18;color:{INK};font-variation-settings:"opsz" 72,"SOFT" 60;}}
.quem{{font-family:"JetBrains Mono";font-size:26px;color:{INK2};margin-top:16px;}}
.nota{{font-family:"Source Serif 4";font-size:30px;line-height:1.4;color:{INK2};}}
.nota i{{font-family:"Source Serif 4 I";font-style:normal;color:{INK};}}
.lab{{font-family:"Archivo";font-stretch:80%;font-weight:600;font-size:28px;letter-spacing:.12em;fill:{INK2};}}
.mono{{font-family:"JetBrains Mono";font-size:28px;fill:{INK2};}}
.serif-i{{font-family:"Source Serif 4 I";font-size:32px;fill:{INK2};}}
.fr{{font-family:"Fraunces";font-weight:320;font-variation-settings:"opsz" 144;fill:{INK};}}
.s24{{font-size:24px;}} .s26{{font-size:26px;}} .s28{{font-size:28px;}} .s30{{font-size:30px;}} .s34{{font-size:34px;}}
.p36{{font-size:36px;}} .q48{{font-size:50px;}}
.minil{{position:absolute;font-family:"JetBrains Mono";font-size:26px;line-height:1.3;color:{INK2};}}
.coda{{font-family:"FrauncesI";font-weight:380;font-size:46px;fill:{INK};font-variation-settings:"opsz" 72,"SOFT" 60;}}
.halo{{paint-order:stroke;stroke:{BG};stroke-width:10px;stroke-linejoin:round;}}
.s56{{font-size:56px;}} .s64{{font-size:64px;}}
"""
out = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="tela" content="{W}x{H}">
<title>Pupila</title>
<style>{css}</style></head>
<body>
<svg class="base" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="{BG}"/>
{chr(10).join(svg)}
</svg>
{chr(10).join(html)}
</body></html>"""
dst = os.path.join(os.path.dirname(__file__), "..", "poster.html")
open(dst, "w", encoding="utf-8").write(out)
print("ok", len(out) // 1024, "KB")
