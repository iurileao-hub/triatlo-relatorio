#!/usr/bin/env python3
"""
Módulo de geração SVG para os diagramas ópticos, astrofísicos e de engenharia
das Zonas 1 e 2 do pôster 'O OLHO DE 550 UA'.
Todas as fontes em SVG usam tamanho >= 24 px (em viewBox 1:1 com pixels).
"""

import math
import random
import physics as P

# Paleta do observatório
BG_DEEP   = "#070B13"
BG_PANEL  = "#0D1524"
GRID_LINE = "#1C2940"
RULE_LINE = "#2C3E5E"
INK_IVORY = "#F2EDE2"
INK_SOFT  = "#C5D0E0"
INK_MUTED = "#8FA1BE"
GOLD      = "#F4BA4E"
GOLD_PALE = "#FFE5A3"
GOLD_DEEP = "#C27D22"
VERMILION = "#EA5F40"
TEAL      = "#3AD5C8"
TEAL_DEEP = "#1A7D7A"


def fmt_pt(val, dec=1):
    """Formata número no padrão brasileiro (vírgula decimal, ponto de milhar)."""
    s = f"{val:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ssub(text):
    """Subscrito tipográfico SVG com corpo mínimo garantido de 24 px."""
    return f'<tspan baseline-shift="-22%" font-size="24">{text}</tspan>'


def bessel_j0(x):
    """Função de Bessel J0(x) por série de potências / expansão assintótica."""
    ax = abs(x)
    if ax < 8.0:
        term = 1.0
        total = 1.0
        half_x_sq = -0.25 * ax * ax
        for k in range(1, 28):
            term *= half_x_sq / (k * k)
            total += term
        return total
    else:
        return math.sqrt(2.0 / (math.pi * ax)) * math.cos(ax - math.pi / 4.0)


# =============================================================================
# 1. FUNDO ASTRONÔMICO MESTRE (4950 x 7000)
# =============================================================================
def svg_master_background():
    rng = random.Random(5502098)
    parts = []
    parts.append(
        '<svg class="bg-master" width="4950" height="7000" viewBox="0 0 4950 7000" '
        'xmlns="http://www.w3.org/2000/svg">'
    )
    parts.append("""
    <defs>
      <radialGradient id="bgSolarHalo" cx="50%" cy="25.8%" r="42%">
        <stop offset="0%" stop-color="#3B2912" stop-opacity="0.58"/>
        <stop offset="28%" stop-color="#1A1A28" stop-opacity="0.35"/>
        <stop offset="68%" stop-color="#0B111E" stop-opacity="0.15"/>
        <stop offset="100%" stop-color="#070B13" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="bgBridgeGlow" cx="50%" cy="85%" r="36%">
        <stop offset="0%" stop-color="#11363A" stop-opacity="0.40"/>
        <stop offset="60%" stop-color="#0B1624" stop-opacity="0.12"/>
        <stop offset="100%" stop-color="#070B13" stop-opacity="0"/>
      </radialGradient>
    </defs>
    """)
    parts.append('<rect width="4950" height="7000" fill="#070B13"/>')
    parts.append('<rect width="4950" height="7000" fill="url(#bgSolarHalo)"/>')
    parts.append('<rect width="4950" height="7000" fill="url(#bgBridgeGlow)"/>')

    # Campo estelar determinístico com cores espectrais realistas (O/B, A/F, G, K/M)
    star_colors = ["#CFE3FF", "#F5F7FF", "#FFF4DC", "#FFD9A6", "#B8D4FF"]
    for _ in range(740):
        x = rng.uniform(70, 4880)
        y = rng.uniform(70, 6930)
        r = rng.choices([1.1, 1.7, 2.5, 3.4], weights=[62, 26, 9, 3])[0]
        op = rng.uniform(0.14, 0.52)
        col = rng.choice(star_colors)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" opacity="{op:.2f}"/>')

    # Moldura astrométrica externa de placa de observatório
    parts.append('<rect x="78" y="78" width="4794" height="6844" fill="none" stroke="#243552" stroke-width="2"/>')
    parts.append('<rect x="92" y="92" width="4766" height="6816" fill="none" stroke="#18243A" stroke-width="1"/>')

    # Marcas de coordenadas nas bordas
    for i in range(1, 12):
        x = 78 + i * (4794 / 12.0)
        parts.append(f'<line x1="{x:.1f}" y1="78" x2="{x:.1f}" y2="98" stroke="#364C72" stroke-width="1.5"/>')
        parts.append(f'<line x1="{x:.1f}" y1="6902" x2="{x:.1f}" y2="6922" stroke="#364C72" stroke-width="1.5"/>')
    for j in range(1, 18):
        y = 78 + j * (6844 / 18.0)
        parts.append(f'<line x1="78" y1="{y:.1f}" x2="98" y2="{y:.1f}" stroke="#364C72" stroke-width="1.5"/>')
        parts.append(f'<line x1="4852" y1="{y:.1f}" x2="4872" y2="{y:.1f}" stroke="#364C72" stroke-width="1.5"/>')

    # Linha axial central sutil (o eixo óptico contínuo do pôster)
    parts.append('<line x1="2475" y1="1060" x2="2475" y2="3380" stroke="#F4BA4E" stroke-width="1.2" stroke-dasharray="10 14" opacity="0.25"/>')
    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 2. ESPECTRO INFRAVERMELHO DE ALBA (2091) — 1696 x 436 px (encaixe exato!)
# =============================================================================
def svg_ir_spectrum():
    w, h = 1696, 436
    x0, x1 = 128, 1650
    y0, y1 = 68, 338
    lam_min, lam_max = 5.0, 14.0

    def lx(lam):
        return x0 + (lam - lam_min) / (lam_max - lam_min) * (x1 - x0)

    def ty(trans):
        return y1 - (trans - 0.25) / 0.80 * (y1 - y0)

    features = [
        (6.25, 0.34, 0.38, "nat"),   # H2O
        (7.60, 0.14, 0.22, "nat"),   # CH4
        (7.79, 0.08, 0.42, "tech"),  # CF4
        (9.60, 0.28, 0.32, "nat"),   # O3
        (10.55, 0.09, 0.48, "tech"), # SF6
        (12.60, 0.24, 0.18, "nat"),  # CO2
        (13.60, 0.45, 0.35, "nat"),  # CO2
    ]

    rng = random.Random(2091)
    pts_obs = []
    pts_nat = []
    steps = 360
    for i in range(steps + 1):
        lam = lam_min + (lam_max - lam_min) * i / steps
        t_nat = 0.97 - 0.015 * math.sin(lam * 1.4)
        t_tech = 0.0
        for c_lam, sig, depth, kind in features:
            dip = depth * math.exp(-0.5 * ((lam - c_lam) / sig) ** 2)
            if kind == "nat":
                t_nat -= dip
            else:
                t_tech += dip
        noise = rng.gauss(0, 0.008)
        t_obs = max(0.28, min(1.02, t_nat - t_tech + noise))
        t_nat_c = max(0.28, min(1.02, t_nat))
        pts_obs.append(f"{lx(lam):.1f},{ty(t_obs):.1f}")
        pts_nat.append(f"{lx(lam):.1f},{ty(t_nat_c):.1f}")

    anom_polys = []
    for c_lam, span in [(7.79, 0.26), (10.55, 0.30)]:
        poly = []
        sub_n = 40
        for k in range(sub_n + 1):
            lam = (c_lam - span) + 2 * span * k / sub_n
            t_nat = 0.97 - 0.015 * math.sin(lam * 1.4)
            t_tech = 0.0
            for cl, sig, depth, kind in features:
                dip = depth * math.exp(-0.5 * ((lam - cl) / sig) ** 2)
                if kind == "nat":
                    t_nat -= dip
                else:
                    t_tech += dip
            poly.append((lx(lam), ty(max(0.28, t_nat - t_tech)), ty(max(0.28, t_nat))))
        top_edge = " ".join(f"{p[0]:.1f},{p[2]:.1f}" for p in poly)
        bot_edge = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in reversed(poly))
        anom_polys.append(f'<polygon points="{top_edge} {bot_edge}" fill="{VERMILION}" opacity="0.34"/>')

    grid_lines = []
    for tv in [0.4, 0.6, 0.8, 1.0]:
        yy = ty(tv)
        grid_lines.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID_LINE}" stroke-width="1.5"/>')
        grid_lines.append(f'<text x="{x0 - 16}" y="{yy + 9:.1f}" text-anchor="end" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="25">{int(tv*100)}%</text>')

    for lv in range(5, 15):
        xx = lx(lv)
        grid_lines.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" stroke="{GRID_LINE}" stroke-width="1.2" stroke-dasharray="4 8"/>')
        grid_lines.append(f'<text x="{xx:.1f}" y="{y1 + 34}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="25">{lv} µm</text>')

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
      <rect width="{w}" height="{h}" fill="#0A111E" rx="6"/>
      {"".join(grid_lines)}
      <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2"/>
      <line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2"/>
      {"".join(anom_polys)}
      <polyline points="{" ".join(pts_nat)}" fill="none" stroke="{INK_MUTED}" stroke-width="2" stroke-dasharray="8 6" opacity="0.65"/>
      <polyline points="{" ".join(pts_obs)}" fill="none" stroke="{TEAL}" stroke-width="3.2"/>

      <text x="{lx(6.25):.1f}" y="{ty(0.55) + 32:.1f}" text-anchor="middle" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="25">H₂O</text>
      <text x="{lx(9.60):.1f}" y="{ty(0.62) + 32:.1f}" text-anchor="middle" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="25">O₃</text>
      <text x="{lx(13.35):.1f}" y="{ty(0.64) + 32:.1f}" text-anchor="middle" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="25">CO₂</text>

      <line x1="{lx(7.79):.1f}" y1="{ty(0.42):.1f}" x2="{lx(7.79):.1f}" y2="108" stroke="{VERMILION}" stroke-width="2" stroke-dasharray="4 4"/>
      <circle cx="{lx(7.79):.1f}" cy="{ty(0.43):.1f}" r="7" fill="{VERMILION}"/>
      <rect x="{lx(7.79)-148:.1f}" y="26" width="296" height="72" rx="4" fill="#1C1216" stroke="{VERMILION}" stroke-width="2"/>
      <text x="{lx(7.79):.1f}" y="58" text-anchor="middle" fill="{VERMILION}" font-family="IBM Plex Mono" font-weight="700" font-size="26">CF₄ · 7,79 µm</text>
      <text x="{lx(7.79):.1f}" y="86" text-anchor="middle" fill="{INK_IVORY}" font-family="Archivo" font-size="24">vida útil: 50.000 anos</text>

      <line x1="{lx(10.55):.1f}" y1="{ty(0.46):.1f}" x2="{lx(10.55):.1f}" y2="108" stroke="{VERMILION}" stroke-width="2" stroke-dasharray="4 4"/>
      <circle cx="{lx(10.55):.1f}" cy="{ty(0.47):.1f}" r="7" fill="{VERMILION}"/>
      <rect x="{lx(10.55)-160:.1f}" y="26" width="320" height="72" rx="4" fill="#1C1216" stroke="{VERMILION}" stroke-width="2"/>
      <text x="{lx(10.55):.1f}" y="58" text-anchor="middle" fill="{VERMILION}" font-family="IBM Plex Mono" font-weight="700" font-size="26">SF₆ · 10,55 µm</text>
      <text x="{lx(10.55):.1f}" y="86" text-anchor="middle" fill="{INK_IVORY}" font-family="Archivo" font-size="24">120 ppt · origem sintética</text>

      <text x="{(x0+x1)/2:.1f}" y="{h - 14}" text-anchor="middle" fill="{INK_MUTED}" font-family="Archivo" font-weight="600" font-size="25" letter-spacing="1.4">COMPRIMENTO DE ONDA NO INFRAVERMELHO MÉDIO (µm) — INTERFERÔMETRO VÉRITAS L2, 2091</text>
      <text x="34" y="{(y0+y1)/2:.1f}" text-anchor="middle" fill="{INK_MUTED}" font-family="Archivo" font-weight="600" font-size="24" transform="rotate(-90 34 {(y0+y1)/2:.1f})">TRANSMITÂNCIA</text>
    </svg>'''


# =============================================================================
# 3. CONE DE LUZ CAUSAL (1976–2138) — 4590 x 210 px (ESPAÇAMENTO LIMPO, ZERO SOBREPOSIÇÃO!)
# =============================================================================
def svg_light_cone_timeline():
    w, h = 4590, 210
    x0, x1 = 355, 4520
    y_earth = 64
    y_alba = 154

    # Coordenadas X estritamente monotônicas entre as duas trilhas (escala expandida pós-2090)
    pos_earth = {
        "1976": 450,
        "2091": 2120,
        "2098": 2660,
        "2102": 3130,
        "2129": 3620,
        "2138": 4240,
    }
    # Em Alba, 2014 < 2052 < 2092–99 (alinhado sob 2091–2098, estritamente ANTES de 2102!)
    pos_alba = {
        "2014": 1200,
        "2052": 1680,
        "2095": 2580,
    }

    # Três raios diagonais de 38,4 anos-luz ligando Terra <-> Alba (monotonicidade causal exata!)
    rays = [
        (pos_earth["1976"], y_earth, pos_alba["2014"], y_alba,  GOLD_PALE, "38,4 anos-luz"),
        (pos_alba["2052"],  y_alba,  pos_earth["2091"], y_earth, VERMILION, "38,4 anos-luz"),
        (pos_alba["2095"],  y_alba,  pos_earth["2138"], y_earth, TEAL,      "luz das 4 varreduras (38,4 al)"),
    ]
    ray_svg = []
    # Feixe translúcido das 4 varreduras (2092-99 em Alba -> 2129-2138 no Sistema Solar)
    ray_svg.append(
        f'<polygon points="{pos_alba["2095"]-65},{y_alba} {pos_alba["2095"]+65},{y_alba} '
        f'{pos_earth["2138"]},{y_earth} {pos_earth["2129"]},{y_earth}" fill="{TEAL}" opacity="0.11"/>'
    )
    for xa, ya, xb, yb, col, lbl in rays:
        mx, my = (xa + xb) / 2.0, (ya + yb) / 2.0
        bw = 432 if "varreduras" in lbl else 224
        ray_svg.append(
            f'<line x1="{xa:.1f}" y1="{ya}" x2="{xb:.1f}" y2="{yb}" '
            f'stroke="{col}" stroke-width="3.5" stroke-dasharray="10 6" marker-end="url(#arr_{col[1:]})"/>'
        )
        ray_svg.append(
            f'<rect x="{mx - bw/2:.1f}" y="{my - 18:.1f}" width="{bw}" height="34" rx="4" fill="#09101D" stroke="{col}" stroke-width="1" opacity="0.95"/>'
        )
        ray_svg.append(
            f'<text x="{mx:.1f}" y="{my + 7:.1f}" text-anchor="middle" fill="{col}" font-family="IBM Plex Mono" font-weight="600" font-size="24">{lbl}</text>'
        )

    earth_events = [
        (pos_earth["1976"], "1976", "CFCs industriais", GOLD_PALE, "start", -8),
        (pos_earth["2091"], "2091", "Véritas detecta SF₆/CF₄", VERMILION, "middle", 0),
        (pos_earth["2098"], "2098", "Lançamento Ocular", INK_IVORY, "middle", 0),
        (pos_earth["2102"], "2102", "Periélio 4,5 R☉", GOLD, "middle", 0),
        (pos_earth["2129"], "2129", "Chegada 550 UA", GOLD, "middle", 0),
        (pos_earth["2138"], "2138", "Trava 712 UA · 13,54 GB", TEAL, "middle", 0),
    ]
    alba_events = [
        (pos_alba["2014"], "2014", "Alba recebe luz da Terra de 1976", GOLD_PALE, "end", 12),
        (pos_alba["2052"], "2052", "Alba ergue o Glifo + farol 450 UA", VERMILION, "start", -12),
        (pos_alba["2095"], "2092–99", "Emissão dos fótons fotografados em 2130–38", TEAL, "start", -14),
    ]

    nodes = []
    for x, ystr, desc, col, anchor, dx in earth_events:
        nodes.append(f'<circle cx="{x:.1f}" cy="{y_earth}" r="9" fill="{col}" stroke="#070B13" stroke-width="3"/>')
        nodes.append(
            f'<text x="{x + dx:.1f}" y="{y_earth - 24}" text-anchor="{anchor}" fill="{col}" '
            f'font-family="IBM Plex Mono" font-weight="700" font-size="25">{ystr} '
            f'<tspan fill="{INK_SOFT}" font-family="Archivo" font-weight="400" font-size="24">· {desc}</tspan></text>'
        )

    for x, ystr, desc, col, anchor, dx in alba_events:
        nodes.append(f'<circle cx="{x:.1f}" cy="{y_alba}" r="9" fill="{col}" stroke="#070B13" stroke-width="3"/>')
        nodes.append(
            f'<text x="{x + dx:.1f}" y="{y_alba + 36}" text-anchor="{anchor}" fill="{col}" '
            f'font-family="IBM Plex Mono" font-weight="700" font-size="25">{ystr} '
            f'<tspan fill="{INK_SOFT}" font-family="Archivo" font-weight="400" font-size="24">· {desc}</tspan></text>'
        )

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="arr_FFE5A3" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,1 L9,5 L0,9 Z" fill="{GOLD_PALE}"/></marker>
        <marker id="arr_EA5F40" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,1 L9,5 L0,9 Z" fill="{VERMILION}"/></marker>
        <marker id="arr_3AD5C8" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,1 L9,5 L0,9 Z" fill="{TEAL}"/></marker>
      </defs>
      <rect width="{w}" height="{h}" rx="8" fill="#0B1220" stroke="#243552" stroke-width="1.8"/>
      <text x="34" y="{y_earth + 9}" fill="{GOLD}" font-family="Archivo" font-weight="700" font-size="28" letter-spacing="1.8">SISTEMA SOLAR</text>
      <text x="34" y="{y_alba + 9}" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="28" letter-spacing="1.8">ALBA (38,4 AL)</text>
      <line x1="{x0}" y1="{y_earth}" x2="{x1}" y2="{y_earth}" stroke="#33496D" stroke-width="3"/>
      <line x1="{x0}" y1="{y_alba}" x2="{x1}" y2="{y_alba}" stroke="#234F5B" stroke-width="3"/>
      {"".join(ray_svg)}
      {"".join(nodes)}
    </svg>'''


# =============================================================================
# 4. PEÇA CENTRAL MONUMENTAL: LENTE GRAVITACIONAL DO SOL — 1630 x 2220 px
# =============================================================================
def svg_central_gravitational_lens():
    w, h = 1630, 2220
    cx = w / 2.0        # 815
    sun_y = 695.0
    r_sun = 225.0

    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append("""
    <defs>
      <radialGradient id="sunCore" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#FFFDF4"/>
        <stop offset="55%" stop-color="#FFE18A"/>
        <stop offset="84%" stop-color="#F4A836"/>
        <stop offset="100%" stop-color="#D96B1F"/>
      </radialGradient>
      <radialGradient id="sunCorona1" cx="50%" cy="50%" r="50%">
        <stop offset="32%" stop-color="#F6B84C" stop-opacity="0.58"/>
        <stop offset="56%" stop-color="#D97326" stop-opacity="0.22"/>
        <stop offset="82%" stop-color="#6B3718" stop-opacity="0.06"/>
        <stop offset="100%" stop-color="#070B13" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="causticBeam" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#FFE69A" stop-opacity="0.95"/>
        <stop offset="65%" stop-color="#F4BA4E" stop-opacity="0.72"/>
        <stop offset="100%" stop-color="#3AD5C8" stop-opacity="0.85"/>
      </linearGradient>
      <filter id="glowSoft" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="8" result="b"/>
        <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    """)

    parts.append(f'<rect x="6" y="6" width="{w-12}" height="{h-12}" rx="10" fill="#090E19" stroke="#283A58" stroke-width="2"/>')
    parts.append(f'<text x="{cx}" y="62" text-anchor="middle" fill="{GOLD}" font-family="Archivo" font-weight="700" font-size="30" letter-spacing="3">EIXO ÓPTICO DA LENTE GRAVITACIONAL SOLAR</text>')
    parts.append(f'<text x="{cx}" y="102" text-anchor="middle" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="26">α(b) = 4GM☉ / (c²·b) = 1,751&quot; · (R☉/b)   |   z₀ = R☉² / (2·rₛ) = 547,74 UA</text>')

    # Grade de curvatura do espaço-tempo
    for k in range(-9, 10):
        x_base = cx + k * 82
        d_pts = []
        for s in range(0, 52):
            yy = 160 + s * 22
            dx = x_base - cx
            dy = yy - sun_y
            dist = math.hypot(dx, dy)
            pull = 72.0 * math.exp(-((dist / 360.0) ** 2))
            if dist > 1:
                px = x_base - pull * (dx / dist) * 0.62
                py = yy - pull * (dy / dist) * 0.25
            else:
                px, py = x_base, yy
            d_pts.append(f"{px:.1f},{py:.1f}")
        parts.append(f'<polyline points="{" ".join(d_pts)}" fill="none" stroke="#1E314F" stroke-width="1.3" opacity="0.55"/>')

    for j in range(0, 26):
        y_base = 175 + j * 44
        d_pts = []
        for s in range(-18, 19):
            xx = cx + s * 43
            dx = xx - cx
            dy = y_base - sun_y
            dist = math.hypot(dx, dy)
            pull = 68.0 * math.exp(-((dist / 350.0) ** 2))
            if dist > 1:
                px = xx - pull * (dx / dist) * 0.25
                py = y_base - pull * (dy / dist) * 0.65
            else:
                px, py = xx, y_base
            d_pts.append(f"{px:.1f},{py:.1f}")
        parts.append(f'<polyline points="{" ".join(d_pts)}" fill="none" stroke="#1E314F" stroke-width="1.3" opacity="0.55"/>')

    for wy in [168, 214, 260]:
        parts.append(f'<line x1="160" y1="{wy}" x2="{w-160}" y2="{wy}" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="12 10" opacity="0.45"/>')
    parts.append(f'<rect x="{cx-360}" y="132" width="720" height="44" rx="4" fill="#090E19" opacity="0.92"/>')
    parts.append(f'<text x="{cx}" y="163" text-anchor="middle" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="27" letter-spacing="2">▼ FRENTES DE ONDA PARALELAS DE ALBA (38,4 ANOS-LUZ) ▼</text>')

    def z_to_y(z_au):
        return 1380.0 + (z_au - 547.74) / (750.0 - 547.74) * 530.0

    ray_specs = [
        (547.74, 1.02, GOLD_PALE, 3.4),
        (565.0,  1.12, GOLD,      2.6),
        (610.0,  1.26, GOLD,      2.8),
        (662.0,  1.42, "#7AE0CE", 3.0),
        (712.0,  1.60, TEAL,      3.6),
        (775.0,  1.86, "#3C6E85", 2.0),
        (840.0,  2.16, "#2B4A62", 1.6),
    ]

    for z_au, b_fac, col, sw in ray_specs:
        b_px = r_sun * b_fac
        yf = z_to_y(z_au)
        for sign in (-1, 1):
            x_in = cx + sign * b_px
            y_bend_start = sun_y - 210
            y_bend_end = sun_y + 185
            slope_x = (cx - x_in) / (yf - sun_y)
            y_past = min(1940, yf + 150)
            x_past = cx + slope_x * (y_past - yf)
            path_d = (
                f"M {x_in:.1f} 178 "
                f"L {x_in:.1f} {y_bend_start:.1f} "
                f"Q {x_in:.1f} {sun_y:.1f} {cx + sign * b_px * 0.88:.1f} {y_bend_end:.1f} "
                f"L {cx:.1f} {yf:.1f} "
                f"L {x_past:.1f} {y_past:.1f}"
            )
            parts.append(f'<path d="{path_d}" fill="none" stroke="{col}" stroke-width="{sw}" opacity="0.82"/>')

    # Sombra geométrica central atrás do Sol + pill limpa de legenda
    parts.append(
        f'<polygon points="{cx - r_sun*1.02:.1f},{sun_y} {cx + r_sun*1.02:.1f},{sun_y} {cx:.1f},{z_to_y(547.74):.1f}" '
        f'fill="#05080F" opacity="0.76"/>'
    )
    parts.append(f'<rect x="{cx - 215}" y="{sun_y + 356:.1f}" width="430" height="82" rx="6" fill="#070C16" stroke="#243652" stroke-width="1.2" opacity="0.94"/>')
    parts.append(f'<text x="{cx}" y="{sun_y + 390:.1f}" text-anchor="middle" fill="{INK_SOFT}" font-family="Archivo" font-weight="700" font-size="25" letter-spacing="1.4">ZONA DE SOMBRA SOLAR</text>')
    parts.append(f'<text x="{cx}" y="{sun_y + 422:.1f}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">z &lt; 547,74 UA: luz bloqueada</text>')

    # Coroa e Sol monumental
    parts.append(f'<circle cx="{cx}" cy="{sun_y}" r="500" fill="url(#sunCorona1)"/>')
    for ang_deg in range(0, 360, 18):
        rad = math.radians(ang_deg)
        length = r_sun * (1.42 + 0.35 * abs(math.cos(rad * 2)))
        x1s = cx + r_sun * 0.96 * math.cos(rad)
        y1s = sun_y + r_sun * 0.96 * math.sin(rad)
        x2s = cx + length * math.cos(rad)
        y2s = sun_y + length * math.sin(rad)
        parts.append(f'<line x1="{x1s:.1f}" y1="{y1s:.1f}" x2="{x2s:.1f}" y2="{y2s:.1f}" stroke="{GOLD_PALE}" stroke-width="2.2" opacity="0.22"/>')

    parts.append(f'<circle cx="{cx}" cy="{sun_y}" r="{r_sun*1.14:.1f}" fill="none" stroke="{TEAL}" stroke-width="2" stroke-dasharray="6 6" opacity="0.65"/>')
    parts.append(f'<circle cx="{cx}" cy="{sun_y}" r="{r_sun}" fill="url(#sunCore)" filter="url(#glowSoft)"/>')
    for rr in [65, 125, 178]:
        parts.append(f'<circle cx="{cx}" cy="{sun_y}" r="{rr}" fill="none" stroke="#FFF8DC" stroke-width="1.2" opacity="0.24"/>')
    parts.append(f'<text x="{cx}" y="{sun_y - 18}" text-anchor="middle" fill="#3B1E05" font-family="Fraunces" font-weight="700" font-size="54">SOL</text>')
    parts.append(f'<text x="{cx}" y="{sun_y + 26}" text-anchor="middle" fill="#4A2708" font-family="IBM Plex Mono" font-weight="700" font-size="26">M☉ = 1,99×10³⁰ kg</text>')
    parts.append(f'<text x="{cx}" y="{sun_y + 58}" text-anchor="middle" fill="#4A2708" font-family="IBM Plex Mono" font-size="25">R☉ = 695.700 km</text>')
    parts.append(f'<text x="{cx}" y="{sun_y + 90}" text-anchor="middle" fill="#4A2708" font-family="IBM Plex Mono" font-size="25">rₛ = 2.953,3 m</text>')

    # Anotação do parâmetro de impacto b alinhada exatamente ao raio de 712 UA (1,60 * r_sun = 1,14 R☉)
    b_end_x = cx + r_sun * 1.60
    parts.append(f'<line x1="{cx}" y1="{sun_y - r_sun - 38}" x2="{b_end_x:.1f}" y2="{sun_y - r_sun - 38}" stroke="{GOLD_PALE}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{cx}" y1="{sun_y - r_sun - 52}" x2="{cx}" y2="{sun_y - r_sun - 24}" stroke="{GOLD_PALE}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{b_end_x:.1f}" y1="{sun_y - r_sun - 52}" x2="{b_end_x:.1f}" y2="{sun_y - r_sun - 24}" stroke="{GOLD_PALE}" stroke-width="2.5"/>')
    parts.append(f'<rect x="{cx + 12}" y="{sun_y - r_sun - 86}" width="376" height="38" rx="4" fill="#090E19" opacity="0.94"/>')
    parts.append(f'<text x="{cx + 200}" y="{sun_y - r_sun - 58}" text-anchor="middle" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-size="25">parâmetro b = 1,02–1,14 R☉</text>')

    # Caixa "POR QUE UMA LINHA FOCAL?" mais larga (428 px, zero aperto!)
    parts.append(f'<rect x="44" y="{sun_y + 150}" width="428" height="114" rx="6" fill="#0E1729" stroke="{GOLD_DEEP}" stroke-width="1.8"/>')
    parts.append(f'<text x="66" y="{sun_y + 188}" fill="{GOLD}" font-family="Archivo" font-weight="700" font-size="26">POR QUE UMA LINHA FOCAL?</text>')
    parts.append(f'<text x="66" y="{sun_y + 222}" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="25">Ao contrário de uma lupa de vidro,</text>')
    parts.append(f'<text x="66" y="{sun_y + 252}" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="25">raios mais distantes dobram menos.</text>')

    # Linha Cáustica Focal brilhante
    y_z0 = z_to_y(547.74)
    y_zmax = z_to_y(750.0)
    parts.append(f'<line x1="{cx}" y1="{y_z0:.1f}" x2="{cx}" y2="{y_zmax:.1f}" stroke="url(#causticBeam)" stroke-width="10" filter="url(#glowSoft)"/>')
    parts.append(f'<line x1="{cx}" y1="{y_z0:.1f}" x2="{cx}" y2="{y_zmax:.1f}" stroke="#FFFFFF" stroke-width="2.5"/>')

    # 5 marcos ao longo da linha focal (com pills perfeitamente dimensionadas!)
    milestones = [
        (547.74, "547,7 UA · Foco mínimo (b = 1,00 R☉)", "left",  GOLD_PALE),
        (565.0,  "565 UA · Varredura I (2130 · 140 km/px)", "right", GOLD),
        (610.0,  "610 UA · Varredura II (2132 · 48 km/px)", "left",  GOLD),
        (662.0,  "662 UA · Varredura III (2135 · 18 km/px)", "right", "#7AE0CE"),
        (712.0,  "712 UA · Varredura IV + Ponte (11 km/px)", "left", TEAL),
    ]
    for z_au, text, side, col in milestones:
        yy = z_to_y(z_au)
        parts.append(f'<circle cx="{cx}" cy="{yy:.1f}" r="10" fill="{col}" stroke="#070B13" stroke-width="3"/>')
        if side == "right":
            parts.append(f'<line x1="{cx+12}" y1="{yy:.1f}" x2="{cx+70}" y2="{yy:.1f}" stroke="{col}" stroke-width="2"/>')
            parts.append(f'<rect x="{cx+74}" y="{yy-24:.1f}" width="698" height="48" rx="4" fill="#0B1322" stroke="{col}" stroke-width="1.6"/>')
            parts.append(f'<text x="{cx+92}" y="{yy+9:.1f}" fill="{col}" font-family="IBM Plex Mono" font-weight="600" font-size="25">{text}</text>')
        else:
            parts.append(f'<line x1="{cx-12}" y1="{yy:.1f}" x2="{cx-70}" y2="{yy:.1f}" stroke="{col}" stroke-width="2"/>')
            parts.append(f'<rect x="{cx-772}" y="{yy-24:.1f}" width="698" height="48" rx="4" fill="#0B1322" stroke="{col}" stroke-width="1.6"/>')
            parts.append(f'<text x="{cx-92}" y="{yy+9:.1f}" text-anchor="end" fill="{col}" font-family="IBM Plex Mono" font-weight="600" font-size="25">{text}</text>')

    # Caixa inferior: O Cilindro Fantasma de 3,58 km (equação perfeitamente encaixada!)
    parts.append(f'<rect x="52" y="1950" width="{w-104}" height="228" rx="8" fill="#0D1627" stroke="{TEAL_DEEP}" stroke-width="2"/>')
    parts.append(f'<text x="84" y="1994" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="28" letter-spacing="1.4">O PLANO FOCAL FANTASMA — UM PLANETA DE 14.271 KM COMPRIMIDO EM 3,58 KM</text>')
    parts.append(f'<text x="84" y="2034" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="27">A 610 UA, toda a luz de Alba é projetada de cabeça para baixo num disco invisível de apenas 3,58 km de largura</text>')
    parts.append(f'<text x="84" y="2070" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="27">flutuando no vácuo interestelar. Cada sonda Ocular varre esse cilindro pixel por pixel, como uma agulha óptica.</text>')

    # Elipse do disco projetado invertido + 9 sondas varrendo a imagem fantasma
    parts.append(f'<ellipse cx="282" cy="2128" rx="176" ry="30" fill="#102C36" stroke="{TEAL}" stroke-width="2.2" opacity="0.90"/>')
    parts.append(f'<ellipse cx="268" cy="2126" rx="92" ry="15" fill="#2A6B62" opacity="0.45"/>')
    parts.append(f'<ellipse cx="332" cy="2131" rx="48" ry="10" fill="#A67A4B" opacity="0.42"/>')
    parts.append(f'<text x="488" y="2137" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="600" font-size="26">D{ssub("img")} = 14.271 km × (610 UA / 38,4 al) = 3,58 km</text>')
    for idx in range(9):
        px = 152 + idx * 32
        py = 2128 + math.sin(idx * 1.4) * 14
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="{GOLD_PALE}" stroke="#070B13" stroke-width="1.5"/>')

    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 5. TRAJETÓRIA SUNDIVER (ATO I) — 1420 x 560 px (ZERO CLIPPING NA ESQUERDA!)
# =============================================================================
def svg_sundiver_trajectory():
    w, h = 1420, 560
    sx, sy = 385, 290
    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<rect width="{w}" height="{h}" rx="6" fill="#0A111E" stroke="#22324F" stroke-width="1.5"/>')

    # Órbitas de referência
    parts.append(f'<circle cx="{sx}" cy="{sy}" r="88" fill="none" stroke="#2D4A6E" stroke-width="1.8" stroke-dasharray="6 6"/>')
    parts.append(f'<circle cx="{sx}" cy="{sy}" r="245" fill="none" stroke="#3A475E" stroke-width="1.8" stroke-dasharray="8 8"/>')
    parts.append(f'<circle cx="{sx}" cy="{sy}" r="36" fill="none" stroke="{VERMILION}" stroke-width="1.8" stroke-dasharray="4 4"/>')

    # Sol
    parts.append(f'<circle cx="{sx}" cy="{sy}" r="24" fill="{GOLD}"/>')
    parts.append(f'<circle cx="{sx}" cy="{sy}" r="42" fill="{GOLD}" opacity="0.16"/>')

    # 1) Terra -> Júpiter
    parts.append(f'<path d="M {sx-62} {sy+62} C {sx+20} {sy+175}, {sx+240} {sy+120}, {sx+220} {sy-108}" fill="none" stroke="{INK_SOFT}" stroke-width="3" stroke-dasharray="8 6"/>')
    # 2) Queda retrógrada Júpiter -> Periélio
    parts.append(f'<path d="M {sx+220} {sy-108} C {sx+180} {sy-190}, {sx-140} {sy-120}, {sx-34} {sy-8}" fill="none" stroke="{GOLD_PALE}" stroke-width="3.6"/>')
    # 3) Queima Oberth + Vela + Escape
    parts.append(f'<path d="M {sx-34} {sy-8} C {sx-30} {sy+45}, {sx+65} {sy+52}, {sx+260} {sy+62} L 1365 {sy+110}" fill="none" stroke="{VERMILION}" stroke-width="4.5"/>')
    parts.append(f'<line x1="{sx+260}" y1="{sy+62}" x2="1365" y2="{sy+110}" stroke="{TEAL}" stroke-width="4.5" stroke-dasharray="14 8"/>')
    parts.append(f'<polygon points="1380,{sy+111} 1352,{sy+98} 1354,{sy+123}" fill="{TEAL}"/>')

    # Terra (com margem confortável à esquerda!)
    parts.append(f'<circle cx="{sx-62}" cy="{sy+62}" r="9" fill="#59A5F5"/>')
    parts.append(f'<text x="34" y="{sy+96}" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="25">2098 · TERRA</text>')
    parts.append(f'<text x="34" y="{sy+126}" fill="{INK_MUTED}" font-family="Archivo" font-size="24">lançamento (9 sondas)</text>')
    parts.append(f'<line x1="{sx-72}" y1="{sy+66}" x2="236" y2="{sy+86}" stroke="#59A5F5" stroke-width="1.6"/>')

    # Júpiter
    parts.append(f'<circle cx="{sx+220}" cy="{sy-108}" r="14" fill="#D9A066"/>')
    parts.append(f'<text x="{sx+244}" y="{sy-118}" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="25">2100 · JÚPITER (5,2 UA)</text>')
    parts.append(f'<text x="{sx+244}" y="{sy-88}" fill="{INK_SOFT}" font-family="Archivo" font-size="24">assistência retrógrada zera velocidade orbital</text>')

    # Periélio
    parts.append(f'<circle cx="{sx-34}" cy="{sy-8}" r="10" fill="{VERMILION}" stroke="#FFF" stroke-width="2.5"/>')
    parts.append(f'<line x1="{sx-34}" y1="{sy-18}" x2="170" y2="118" stroke="{VERMILION}" stroke-width="2"/>')
    parts.append(f'<rect x="28" y="26" width="466" height="92" rx="5" fill="#1D1216" stroke="{VERMILION}" stroke-width="2"/>')
    parts.append(f'<text x="48" y="60" fill="{VERMILION}" font-family="IBM Plex Mono" font-weight="700" font-size="26">2102 · PERIÉLIO 4,5 R☉</text>')
    parts.append(f'<text x="48" y="94" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-size="24">Δv = 3,44 km/s + vela 14.400 m²</text>')

    # Ejeção da vela com pill de fundo para não cruzar a órbita tracejada
    parts.append(f'<circle cx="{sx+260}" cy="{sy+62}" r="9" fill="{GOLD}"/>')
    parts.append(f'<line x1="{sx+260}" y1="{sy+74}" x2="{sx+260}" y2="452" stroke="{GOLD}" stroke-width="2" stroke-dasharray="4 4"/>')
    parts.append(f'<rect x="{sx+92}" y="454" width="336" height="76" rx="5" fill="#0A111E" opacity="0.92"/>')
    parts.append(f'<text x="{sx+260}" y="486" text-anchor="middle" fill="{GOLD}" font-family="IBM Plex Mono" font-weight="700" font-size="25">5 UA · EJEÇÃO DA VELA</text>')
    parts.append(f'<text x="{sx+260}" y="518" text-anchor="middle" fill="{INK_MUTED}" font-family="Archivo" font-size="24">aceleração fotônica concluída</text>')

    # Escape hiperbólico
    parts.append(f'<rect x="805" y="236" width="578" height="122" rx="6" fill="#0D192B" stroke="{TEAL}" stroke-width="2"/>')
    parts.append(f'<text x="832" y="276" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="27">ESCAPE HIPERBÓLICO SEM FREIO</text>')
    parts.append(f'<text x="832" y="312" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="27">v∞ = 94,05 km/s (19,84 UA/ano)</text>')
    parts.append(f'<text x="832" y="342" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="24">27,7 anos do periélio até 550 UA (2129)</text>')

    parts.append(f'<text x="1378" y="454" text-anchor="end" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="26">RUMO A 550 UA ▶</text>')
    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 6. PERFIL DE VELOCIDADE & TEMPERATURA NO PERIÉLIO — 1420 x 400 px
# =============================================================================
def svg_perihelion_profile():
    w, h = 1420, 400
    x0, x1 = 135, 1280
    y0, y1 = 62, 315

    r_min = P.R_PERI / P.AU
    r_max = 600.0
    lr_min, lr_max = math.log10(r_min), math.log10(r_max)

    def rx(r_au):
        return x0 + (math.log10(r_au) - lr_min) / (lr_max - lr_min) * (x1 - x0)

    def vy(v_kms):
        return y1 - (v_kms / 320.0) * (y1 - y0)

    def ty(t_k):
        return y1 - (t_k / 2800.0) * (y1 - y0)

    v_pts = []
    t_pts = []
    for i in range(180):
        frac = i / 179.0
        r_au = 10 ** (lr_min + frac * (lr_max - lr_min))
        r_m = r_au * P.AU
        v_kms = P.velocity_at_r(r_m) / 1000.0
        flux = P.L_SUN / (4 * math.pi * r_m**2)
        t_k = ((0.80 * flux) / (1.05 * P.SIGMA_SB))**0.25
        v_pts.append(f"{rx(r_au):.1f},{vy(v_kms):.1f}")
        t_pts.append(f"{rx(r_au):.1f},{ty(min(2750, t_k)):.1f}")

    x_ticks = [(0.0209, "4,5 R☉"), (0.1, "0,1 UA"), (1.0, "1 UA"), (5.0, "5 UA"), (50.0, "50 UA"), (550.0, "550 UA")]
    grid = []
    for rv, lbl in x_ticks:
        xx = rx(rv)
        grid.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" stroke="{GRID_LINE}" stroke-width="1.3" stroke-dasharray="4 6"/>')
        grid.append(f'<text x="{xx:.1f}" y="{y1 + 34}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">{lbl}</text>')

    for vv in [100, 200, 300]:
        yy = vy(vv)
        grid.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID_LINE}" stroke-width="1.2"/>')
        grid.append(f'<text x="{x0 - 14}" y="{yy + 8:.1f}" text-anchor="end" fill="{TEAL}" font-family="IBM Plex Mono" font-size="24">{vv}</text>')

    for tv in [1000, 2000]:
        yy = ty(tv)
        grid.append(f'<text x="{x1 + 14}" y="{yy + 8:.1f}" text-anchor="start" fill="{VERMILION}" font-family="IBM Plex Mono" font-size="24">{tv} K</text>')

    # Rótulos perfeitamente afastados das curvas!
    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
      <rect width="{w}" height="{h}" rx="6" fill="#0A111E" stroke="#22324F" stroke-width="1.5"/>
      {"".join(grid)}
      <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2"/>
      <line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2"/>
      <line x1="{x0}" y1="{vy(94.05):.1f}" x2="{x1}" y2="{vy(94.05):.1f}" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="8 6" opacity="0.6"/>
      <polyline points="{" ".join(t_pts)}" fill="none" stroke="{VERMILION}" stroke-width="3.2"/>
      <polyline points="{" ".join(v_pts)}" fill="none" stroke="{TEAL}" stroke-width="3.8"/>

      <circle cx="{rx(r_min):.1f}" cy="{vy(294.03):.1f}" r="7" fill="{TEAL}"/>
      <circle cx="{rx(r_min):.1f}" cy="{ty(2542):.1f}" r="7" fill="{VERMILION}"/>
      <line x1="{rx(r_min)+10:.1f}" y1="{vy(294.03):.1f}" x2="{rx(r_min)+72:.1f}" y2="74" stroke="{TEAL}" stroke-width="1.8"/>
      <text x="{rx(r_min)+82:.1f}" y="82" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="25">294,0 km/s (pico pós-Oberth)</text>

      <line x1="{rx(r_min)+10:.1f}" y1="{ty(2542):.1f}" x2="{rx(r_min)+136:.1f}" y2="122" stroke="{VERMILION}" stroke-width="1.8"/>
      <text x="{rx(r_min)+146:.1f}" y="130" fill="{VERMILION}" font-family="IBM Plex Mono" font-weight="700" font-size="25">2.542 K no escudo (3,11 MW/m²)</text>

      <text x="{rx(60.0):.1f}" y="{vy(94.05)-16:.1f}" text-anchor="middle" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="25">v∞ = 94,05 km/s</text>

      <text x="36" y="{(y0+y1)/2:.1f}" text-anchor="middle" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="24" transform="rotate(-90 36 {(y0+y1)/2:.1f})">VELOCIDADE (km/s)</text>
      <text x="{w-28}" y="{(y0+y1)/2:.1f}" text-anchor="middle" fill="{VERMILION}" font-family="Archivo" font-weight="700" font-size="24" transform="rotate(90 {w-28} {(y0+y1)/2:.1f})">ESCUDO (K)</text>
      <text x="{(x0+x1)/2:.1f}" y="{h-14}" text-anchor="middle" fill="{INK_MUTED}" font-family="Archivo" font-weight="600" font-size="25" letter-spacing="1.5">DISTÂNCIA HELIOCÊNTRICA (ESCALA LOGARÍTMICA)</text>
    </svg>'''


# =============================================================================
# 7. ESQUEMA DE ENGENHARIA DA SONDA OCULAR (1 DE 9) — 1420 x 560 px
# =============================================================================
def svg_probe_blueprint():
    w, h = 1420, 560
    cy = 246
    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<rect width="{w}" height="{h}" rx="6" fill="#0A111E" stroke="#22324F" stroke-width="1.5"/>')

    for gx in range(60, w, 60):
        parts.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="424" stroke="#121D30" stroke-width="1"/>')
    for gy in range(60, 424, 60):
        parts.append(f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" stroke="#121D30" stroke-width="1"/>')

    # Coronógrafo
    parts.append(f'<polygon points="210,{cy-108} 232,{cy-90} 232,{cy+90} 210,{cy+108}" fill="#1E2C44" stroke="{GOLD}" stroke-width="2.5"/>')
    parts.append(f'<line x1="232" y1="{cy-80}" x2="355" y2="{cy-70}" stroke="{GOLD_PALE}" stroke-width="2.5"/>')
    parts.append(f'<line x1="232" y1="{cy+80}" x2="355" y2="{cy+70}" stroke="{GOLD_PALE}" stroke-width="2.5"/>')

    # Telescópio 1,2 m
    parts.append(f'<rect x="355" y="{cy-76}" width="250" height="152" rx="4" fill="#131E33" stroke="{TEAL}" stroke-width="2.5"/>')
    parts.append(f'<path d="M 580 {cy-64} Q 548 {cy} 580 {cy+64}" fill="none" stroke="{TEAL}" stroke-width="7"/>')
    parts.append(f'<line x1="382" y1="{cy-22}" x2="382" y2="{cy+22}" stroke="{GOLD_PALE}" stroke-width="5"/>')
    parts.append(f'<polyline points="232,{cy-54} 565,{cy-54} 382,{cy-14} 615,{cy}" fill="none" stroke="{GOLD_PALE}" stroke-width="1.6" opacity="0.7"/>')
    parts.append(f'<polyline points="232,{cy+54} 565,{cy+54} 382,{cy+14} 615,{cy}" fill="none" stroke="{GOLD_PALE}" stroke-width="1.6" opacity="0.7"/>')

    # Barramento + SWIR
    parts.append(f'<rect x="605" y="{cy-60}" width="195" height="120" rx="5" fill="#18253E" stroke="{INK_SOFT}" stroke-width="2.2"/>')
    parts.append(f'<rect x="630" y="{cy-34}" width="66" height="68" rx="3" fill="#0D2C34" stroke="{TEAL}" stroke-width="2"/>')
    parts.append(f'<text x="663" y="{cy+8}" text-anchor="middle" fill="{TEAL}" font-family="IBM Plex Mono" font-size="24">SWIR</text>')

    # RTG Pu-238
    parts.append(f'<line x1="740" y1="{cy-60}" x2="835" y2="{cy-128}" stroke="{INK_MUTED}" stroke-width="6"/>')
    parts.append(f'<rect x="830" y="{cy-154}" width="132" height="52" rx="6" fill="#2A1A16" stroke="{VERMILION}" stroke-width="2.5"/>')
    for fx in range(844, 954, 16):
        parts.append(f'<line x1="{fx}" y1="{cy-162}" x2="{fx}" y2="{cy-94}" stroke="{VERMILION}" stroke-width="2"/>')

    # Enlace laser
    parts.append(f'<line x1="740" y1="{cy+60}" x2="835" y2="{cy+122}" stroke="{INK_MUTED}" stroke-width="5"/>')
    parts.append(f'<path d="M 835 {cy+92} Q 875 {cy+122} 835 {cy+152}" fill="none" stroke="{GOLD}" stroke-width="5"/>')

    # Propulsores Xe
    parts.append(f'<rect x="800" y="{cy-38}" width="54" height="76" rx="3" fill="#162339" stroke="{INK_MUTED}" stroke-width="2"/>')
    parts.append(f'<polygon points="854,{cy-24} 910,{cy-34} 910,{cy+34} 854,{cy+24}" fill="{TEAL}" opacity="0.24"/>')
    parts.append(f'<line x1="854" y1="{cy}" x2="928" y2="{cy}" stroke="{TEAL}" stroke-width="2.5" stroke-dasharray="6 4"/>')

    callouts = [
        (220, cy-112, 42,  58,  "CORONÓGRAFO 1,8 m", "suprime coroa 10⁶×", GOLD),
        (480, cy-80,  408, 58,  "ESPELHO 1,2 m SiC", "óptica visível + 1.610 nm", TEAL),
        (968, cy-128, 1002, 90, "RTG Pu-238 (220 → 91 W)", "meia-vida 87,7 anos", VERMILION),
        (915, cy,     1002, 222,"PROPULSORES Xe (34 kg)", "deriva lateral no plano focal", TEAL),
        (868, cy+122, 1002, 342,"ENLACE LASER 1,0 m", "4,11 dias-luz até a Terra", GOLD_PALE),
    ]
    for x1c, y1c, x2c, y2c, title, sub, col in callouts:
        parts.append(f'<circle cx="{x1c}" cy="{y1c}" r="5.5" fill="{col}"/>')
        if x2c > x1c + 20:
            parts.append(f'<polyline points="{x1c},{y1c} {x2c-16},{y2c+14} {x2c-6},{y2c+14}" fill="none" stroke="{col}" stroke-width="1.8"/>')
            parts.append(f'<text x="{x2c}" y="{y2c+12}" fill="{col}" font-family="IBM Plex Mono" font-weight="700" font-size="25">{title}</text>')
            parts.append(f'<text x="{x2c}" y="{y2c+40}" fill="{INK_SOFT}" font-family="Archivo" font-size="24">{sub}</text>')
        else:
            parts.append(f'<polyline points="{x1c},{y1c} {x1c},{y2c+34}" fill="none" stroke="{col}" stroke-width="1.8"/>')
            parts.append(f'<text x="{x2c}" y="{y2c}" fill="{col}" font-family="IBM Plex Mono" font-weight="700" font-size="25">{title}</text>')
            parts.append(f'<text x="{x2c}" y="{y2c+28}" fill="{INK_SOFT}" font-family="Archivo" font-size="24">{sub}</text>')

    # Barra de orçamento de massa (textos concisos com margem larga à direita!)
    by = 456
    bx0, bw = 42, 1336
    parts.append(f'<text x="{bx0}" y="{by - 12}" fill="{INK_IVORY}" font-family="Archivo" font-weight="700" font-size="25" letter-spacing="1.0">MASSA POR SONDA: 240 kg PÓS-OBERTH → 180 kg APÓS EJEÇÃO DA VELA (5 UA)</text>')
    segs = [
        ("Vela 60 kg (ejetada)", 60, "#8B5A2B"),
        ("Óptica 52 kg", 52, TEAL_DEEP),
        ("RTG 44 kg", 44, "#9C3E2A"),
        ("Barramento 50 kg", 50, "#2B4368"),
        ("Xe 34 kg", 34, "#2B6A7A"),
    ]
    cur_x = bx0
    for lbl, kg, col in segs:
        sw = bw * (kg / 240.0)
        parts.append(f'<rect x="{cur_x:.1f}" y="{by}" width="{sw - 3:.1f}" height="46" rx="3" fill="{col}"/>')
        parts.append(f'<text x="{cur_x + sw/2:.1f}" y="{by + 31}" text-anchor="middle" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="600" font-size="24">{lbl}</text>')
        cur_x += sw

    parts.append(f'<text x="{bx0}" y="538" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">Enxame completo (9 sondas): 1.620 kg no plano focal · Escudo térmico descartado a 1,5 UA</text>')
    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 8. O ANEL DE EINSTEIN NO VISOR DO CORONÓGRAFO (ATO II) — 1420 x 635 px
# =============================================================================
def svg_einstein_ring_viewfinder():
    w, h = 1420, 635
    cx, cy = 375, 318
    r_occ = 162.0
    r_ring = 190.0

    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append("""
    <defs>
      <radialGradient id="corHalo" cx="50%" cy="50%" r="50%">
        <stop offset="48%" stop-color="#F6B84C" stop-opacity="0.48"/>
        <stop offset="68%" stop-color="#D96B27" stop-opacity="0.18"/>
        <stop offset="100%" stop-color="#0A111E" stop-opacity="0"/>
      </radialGradient>
      <filter id="ringGlow" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="5" result="b"/>
        <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    """)
    parts.append(f'<rect width="{w}" height="{h}" rx="6" fill="#0A111E" stroke="#22324F" stroke-width="1.5"/>')

    parts.append(f'<circle cx="{cx}" cy="{cy}" r="272" fill="url(#corHalo)"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="254" fill="none" stroke="#223552" stroke-width="1.5" stroke-dasharray="6 8"/>')
    parts.append(f'<line x1="{cx-270}" y1="{cy}" x2="{cx+270}" y2="{cy}" stroke="#223552" stroke-width="1.2"/>')
    parts.append(f'<line x1="{cx}" y1="{cy-270}" x2="{cx}" y2="{cy+270}" stroke="#223552" stroke-width="1.2"/>')

    n_arc = 72
    for i in range(n_arc):
        a0 = 2 * math.pi * i / n_arc
        a1 = 2 * math.pi * (i + 1.08) / n_arc
        bright = 0.45 + 0.55 * (0.5 + 0.5 * math.cos(a0 - 0.7))
        col = TEAL if bright > 0.72 else GOLD_PALE
        x1a, y1a = cx + r_ring * math.cos(a0), cy + r_ring * math.sin(a0)
        x2a, y2a = cx + r_ring * math.cos(a1), cy + r_ring * math.sin(a1)
        parts.append(
            f'<path d="M {x1a:.1f} {y1a:.1f} A {r_ring} {r_ring} 0 0 1 {x2a:.1f} {y2a:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{3.2 + 4.5*bright:.1f}" opacity="{0.45 + 0.55*bright:.2f}" filter="url(#ringGlow)"/>'
        )

    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_occ}" fill="#05080F" stroke="#364C72" stroke-width="2.5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="142" fill="none" stroke="{GOLD_DEEP}" stroke-width="2" stroke-dasharray="8 6"/>')
    parts.append(f'<text x="{cx}" y="{cy - 22}" text-anchor="middle" fill="{INK_MUTED}" font-family="Archivo" font-weight="700" font-size="26">DISCO OCULTADOR</text>')
    parts.append(f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" fill="{GOLD}" font-family="IBM Plex Mono" font-size="25">Sol: 1,57&quot;</text>')
    parts.append(f'<text x="{cx}" y="{cy + 46}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">máscara: 1,62&quot;</text>')

    rx0 = 702
    parts.append(f'<text x="{rx0}" y="70" fill="{GOLD}" font-family="Archivo" font-weight="700" font-size="30" letter-spacing="1.2">VISÃO DO TELESCÓPIO EM 610 UA</text>')
    parts.append(f'<text x="{rx0}" y="112" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="27">Olhando para trás em direção ao Sol, a sonda não</text>')
    parts.append(f'<text x="{rx0}" y="148" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="27">vê um pontinho: vê toda a luz de um pixel de Alba</text>')
    parts.append(f'<text x="{rx0}" y="184" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="27">esticada num anel fino ao redor da coroa solar.</text>')

    metrics = [
        (f'RAIO DO ANEL DE EINSTEIN (θ{ssub("E")})', "1,66 segundos de arco", "b = 1,055 R☉ (38.300 km acima da fotosfera)", GOLD_PALE),
        ("GANHO ÓPTICO DA LENTE (550 nm)", "2,12 × 10¹¹× no eixo", "7,8 × 10⁸× em média sobre espelho de 1,2 m", TEAL),
        ("DESAFIO CORONAL", "Coroa 10⁶× mais brilhante", "exige ocultador + filtro espectral + 9 sondas", VERMILION),
    ]
    my = 228
    for title, val, sub, col in metrics:
        parts.append(f'<rect x="{rx0}" y="{my}" width="682" height="114" rx="5" fill="#0F192B" stroke="#253959" stroke-width="1.5"/>')
        parts.append(f'<rect x="{rx0}" y="{my}" width="6" height="114" rx="2" fill="{col}"/>')
        parts.append(f'<text x="{rx0+24}" y="{my+34}" fill="{INK_MUTED}" font-family="Archivo" font-weight="700" font-size="24" letter-spacing="1">{title}</text>')
        parts.append(f'<text x="{rx0+24}" y="{my+70}" fill="{col}" font-family="IBM Plex Mono" font-weight="700" font-size="29">{val}</text>')
        parts.append(f'<text x="{rx0+24}" y="{my+100}" fill="{INK_SOFT}" font-family="Archivo" font-size="24">{sub}</text>')
        my += 129

    parts.append(f'<line x1="{cx + r_ring*0.86:.1f}" y1="{cy - r_ring*0.51:.1f}" x2="{rx0 - 16}" y2="106" stroke="{TEAL}" stroke-width="2.2"/>')
    parts.append(f'<circle cx="{cx + r_ring*0.86:.1f}" cy="{cy - r_ring*0.51:.1f}" r="6.5" fill="{TEAL}"/>')

    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 9. COMPARAÇÃO DE ESCALA: ESPELHO EQUIVALENTE — 1420 x 455 px
# =============================================================================
def svg_scale_comparison():
    w, h = 1420, 455
    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<rect width="{w}" height="{h}" rx="6" fill="#0A111E" stroke="#22324F" stroke-width="1.5"/>')
    parts.append(f'<text x="36" y="48" fill="{GOLD}" font-family="Archivo" font-weight="700" font-size="28" letter-spacing="1.2">POR QUE PRECISAMOS DO SOL? — ABERTURA PARA 11 KM/PX A 38,4 AL</text>')

    items = [
        ("Telescópio JWST", 6.5, "6,5 m", "#58739B"),
        ("ELT (Cerro Armazones)", 39.0, "39 m", "#6E8CB8"),
        ("Diâmetro da Terra", 12_742_000.0, "12.742 km", TEAL_DEEP),
        ("Espelho necessário (sem lente)", 22_161_000.0, "22.161 km (1,74× Terra!)", VERMILION),
        ("Lente Gravitacional do Sol", 1_391_400_000.0, "1.391.400 km (2·R☉)", GOLD),
    ]
    x_bar = 475
    max_bar = 900
    log_min, log_max = 0.0, 9.5
    y_cur = 86
    for name, diam_m, label_val, col in items:
        frac = (math.log10(diam_m) - log_min) / (log_max - log_min)
        bw = max(14, frac * max_bar)
        parts.append(f'<text x="{x_bar - 22}" y="{y_cur + 31}" text-anchor="end" fill="{INK_IVORY}" font-family="Archivo" font-weight="600" font-size="26">{name}</text>')
        parts.append(f'<rect x="{x_bar}" y="{y_cur + 3}" width="{max_bar}" height="38" rx="4" fill="#111B2E"/>')
        parts.append(f'<rect x="{x_bar}" y="{y_cur + 3}" width="{bw:.1f}" height="38" rx="4" fill="{col}"/>')
        if bw > 380:
            parts.append(f'<text x="{x_bar + bw - 16:.1f}" y="{y_cur + 30}" text-anchor="end" fill="#070B13" font-family="IBM Plex Mono" font-weight="700" font-size="25">{label_val}</text>')
        else:
            parts.append(f'<text x="{x_bar + bw + 16:.1f}" y="{y_cur + 30}" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="600" font-size="25">{label_val}</text>')
        y_cur += 64

    # Rodapé começando em x = 36 (cabe inteiro com folga!)
    parts.append(f'<text x="36" y="{h - 20}" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">Escala logarítmica (1 m → 10⁹ m) · Limite de difração D = 1,22·λ·d / Δx em λ = 550 nm</text>')
    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 10. PSF DA LENTE GRAVITACIONAL J0² & DECONVOLUÇÃO — 1420 x 455 px (ZERO CLIPPING!)
# =============================================================================
def svg_psf_deconvolution():
    w, h = 1420, 455
    x0, x1 = 96, 725
    y0, y1 = 96, 366
    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<rect width="{w}" height="{h}" rx="6" fill="#0A111E" stroke="#22324F" stroke-width="1.5"/>')
    parts.append(f'<text x="36" y="48" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="28" letter-spacing="1.2">A ASSINATURA DE BORRAMENTO (PSF = J₀²) E A DECONVOLUÇÃO</text>')

    pts = []
    poly_pts = [f"{x0},{y1}"]
    steps = 260
    for i in range(steps + 1):
        u = -14.0 + 28.0 * i / steps
        val = bessel_j0(u) ** 2
        px = x0 + (u + 14.0) / 28.0 * (x1 - x0)
        py = y1 - val * (y1 - y0)
        pts.append(f"{px:.1f},{py:.1f}")
        poly_pts.append(f"{px:.1f},{py:.1f}")
    poly_pts.append(f"{x1},{y1}")

    parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2"/>')
    parts.append(f'<line x1="{(x0+x1)/2:.1f}" y1="{y0-10}" x2="{(x0+x1)/2:.1f}" y2="{y1}" stroke="{GRID_LINE}" stroke-width="1.5" stroke-dasharray="5 5"/>')
    parts.append(f'<polygon points="{" ".join(poly_pts)}" fill="{TEAL}" opacity="0.22"/>')
    parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{TEAL}" stroke-width="3.2"/>')
    parts.append(f'<text x="{(x0+x1)/2:.1f}" y="{y1 + 36}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">Deslocamento radial ρ · I(ρ) ∝ J₀²(k·ρ·θ{ssub("E")})</text>')
    parts.append(f'<text x="54" y="{(y0+y1)/2:.1f}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24" transform="rotate(-90 54 {(y0+y1)/2:.1f})">I / I₀</text>')

    # 3 estágios à direita com quebra limpa em 2 linhas (100% dentro das caixas!)
    rx = 762
    bw = 626
    stages = [
        ("1. SINAL BRUTO", "Cada ponto de Alba espalha luz em anéis 1/ρ", "que se misturam sobre todo o plano focal.", VERMILION),
        ("2. SUBTRAÇÃO CORONAL", "Nove sondas medem a coroa ao mesmo tempo", "em pontos distintos para isolar o ruído solar.", GOLD),
        ("3. DECONVOLUÇÃO", "Inversão matricial de J₀² desfaz os anéis", "e recupera a superfície com até 11 km/px.", TEAL),
    ]
    sy = 78
    for st_title, l1, l2, col in stages:
        parts.append(f'<rect x="{rx}" y="{sy}" width="{bw}" height="110" rx="5" fill="#0F192B" stroke="#223554" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{rx+22}" cy="{sy+28}" r="7.5" fill="{col}"/>')
        parts.append(f'<text x="{rx+40}" y="{sy+36}" fill="{col}" font-family="IBM Plex Mono" font-weight="700" font-size="25">{st_title}</text>')
        parts.append(f'<text x="{rx+20}" y="{sy+68}" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="24">{l1}</text>')
        parts.append(f'<text x="{rx+20}" y="{sy+96}" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="24">{l2}</text>')
        sy += 121

    parts.append('</svg>')
    return "\n".join(parts)
