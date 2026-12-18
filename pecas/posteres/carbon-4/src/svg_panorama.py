#!/usr/bin/env python3
"""
Gera toda a camada vetorial principal <svg id="panorama-svg" width="7000" height="3630">
com mapeamento vertical y_of_z(z_km) de derivada contínua C² (asinh acima de +228 km,
eliminando quinas artificiais na sondagem), Diagrama Interno de Érebo & Fase da Água
no quadrante centro-esquerdo, ilustrações de veículos em voo e zero cruzamentos de texto.
"""

from __future__ import annotations
import math


def y_of_z(z_km: float) -> float:
    """
    Mapeamento contínuo C² por partes z [km] -> y [px] no panorama 7000 x 3620:
      - Oceano [-11,2 .. 0 km]: linear 37,5 px/km (3550 -> 3130 px)
      - Troposfera/estratosfera [0 .. +228 km]: linear 6,50 px/km (3130 -> 1648 px)
      - Exosfera/espaço [+228 .. +6500 km]: asinh suave C² com dy/dz(228) = -6,50 px/km!
    """
    if z_km <= 0.0:
        return 3130.0 + (-z_km / 11.20) * (3550.0 - 3130.0)
    elif z_km <= 228.0:
        return 3130.0 - z_km * 6.50
    else:
        z0 = 38.2
        return 1648.0 - 6.50 * z0 * math.asinh((z_km - 228.0) / z0)


def cubic_bezier_points(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts


def variable_ribbon_svg(points: list[tuple[float, float]], half_widths: list[float], fill: str, opacity: float = 0.85, stroke: str = "none") -> str:
    left_side, right_side = [], []
    n = len(points)
    for i in range(n):
        x, y = points[i]
        if i == 0:
            dx, dy = points[1][0] - x, points[1][1] - y
        elif i == n - 1:
            dx, dy = x - points[i - 1][0], y - points[i - 1][1]
        else:
            dx, dy = points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        hw = half_widths[i]
        left_side.append(f"{x + nx * hw:.1f},{y + ny * hw:.1f}")
        right_side.append(f"{x - nx * hw:.1f},{y - ny * hw:.1f}")
    poly_pts = " ".join(left_side + list(reversed(right_side)))
    st_attr = f' stroke="{stroke}" stroke-width="1.5"' if stroke != "none" else ""
    return f'<polygon points="{poly_pts}" fill="{fill}" fill-opacity="{opacity}"{st_attr}/>'


def halo_text(x: float, y: float, content: str, *, anchor: str = "start", family: str = "JetBrains Mono",
              size: int = 26, weight: str = "600", fill: str = "#F4EFE6", halo: str = "#060A14",
              halo_w: float = 8.5, extra: str = "") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'paint-order="stroke" stroke="{halo}" stroke-width="{halo_w}" stroke-linejoin="round" {extra}>{content}</text>'
    )


def build_panorama_svg(model: dict) -> str:
    pl = model["planet"]
    orb = model["orbit"]
    veh = model["vehicles"]

    p: list[str] = []
    p.append('<svg id="panorama-svg" width="7000" height="3630" viewBox="0 0 7000 3630" xmlns="http://www.w3.org/2000/svg">')

    p.append("""
    <defs>
      <linearGradient id="ribbonAscent" x1="0%" y1="100%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#FF7B47"/>
        <stop offset="28%" stop-color="#E8B954"/>
        <stop offset="68%" stop-color="#56CFE1"/>
        <stop offset="100%" stop-color="#FFD166"/>
      </linearGradient>
      <linearGradient id="ribbonRocket" x1="0%" y1="100%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#FFD166"/>
        <stop offset="55%" stop-color="#FFF3C4"/>
        <stop offset="100%" stop-color="#FF9F1C"/>
      </linearGradient>
      <linearGradient id="reentryPlasma" x1="0%" y1="0%" x2="40%" y2="100%">
        <stop offset="0%" stop-color="#FFD166"/>
        <stop offset="35%" stop-color="#FF5E3A"/>
        <stop offset="72%" stop-color="#FF9F1C"/>
        <stop offset="100%" stop-color="#52B788"/>
      </linearGradient>
      <radialGradient id="claraboiaSphere" cx="42%" cy="35%" r="60%">
        <stop offset="0%" stop-color="#FFF3C4" stop-opacity="0.94"/>
        <stop offset="48%" stop-color="#E8B954" stop-opacity="0.68"/>
        <stop offset="85%" stop-color="#56CFE1" stop-opacity="0.48"/>
        <stop offset="100%" stop-color="#56CFE1" stop-opacity="0.14"/>
      </radialGradient>
      <linearGradient id="lidarCone" x1="0%" y1="100%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#74C69D" stop-opacity="0.34"/>
        <stop offset="100%" stop-color="#56CFE1" stop-opacity="0.02"/>
      </linearGradient>
      <linearGradient id="coreWedge" x1="0%" y1="100%" x2="0%" y2="0%">
        <stop offset="0%" stop-color="#FFB703"/>
        <stop offset="46%" stop-color="#FB5607"/>
        <stop offset="88%" stop-color="#5A2A27"/>
        <stop offset="97%" stop-color="#0D3B66"/>
        <stop offset="100%" stop-color="#56CFE1"/>
      </linearGradient>
      <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="8" result="blur"/>
        <feMerge>
          <feMergeNode in="blur"/>
          <feMergeNode in="SourceGraphic"/>
        </feMerge>
      </filter>
    </defs>
    """)

    # ------------------------------------------------------------------------
    # 1. ESTRATOS HORIZONTAIS DE REFERÊNCIA FÍSICA
    #    Rótulos posizionados no corredor limpo entre a descida de parafoil e a
    #    esteira de reentrada — ZERO linhas cruzando letras!
    # ------------------------------------------------------------------------
    strata = [
        (5800.0, "", "#56CFE1", "6,10", 0.30, 5600, "end"),
        (1000.0, "+1.000 km · Exosfera Livre", "#94A3B8", "4,12", 0.25, 5845, "end"),
        (420.0,  "", "#90E0EF", "10,8", 0.46, 5600, "end"),
        (287.0,  "", "#FF8566", "8,8", 0.40, 5600, "end"),
        (228.0,  "+228 km · Teto do Aeróstato (24,1 mbar · T_pele = 41,6 K)", "#E8B954", "8,6", 0.45, 5580, "middle"),
        (182.0,  "+182 km · A CLARABOIA — Limiar τ_IV = 2/3 (T_ef = 49,5 K · Luz Estelar)", "#8CE8F8", "none", 0.85, 5690, "middle"),
        (142.0,  "+142 km · Inversão Quântica Orto-Para H₂ & Geada CH₄ (9,44 bar)", "#F26444", "10,6", 0.48, 5790, "middle"),
        (98.0,   "", "#8D99AE", "4,10", 0.24, 5600, "end"),
        (22.0,   "+22 km · Tempestades de H₂O / NH₃ (130,4 bar · c_s = 1.143 m/s)", "#E8B954", "4,10", 0.30, 5535, "end"),
    ]

    for z_val, label, col, dash, op, lx_pos, l_anc in strata:
        yy = y_of_z(z_val)
        sw = 3.2 if z_val == 182.0 else 1.5
        dash_attr = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        p.append(f'<line x1="955" y1="{yy:.1f}" x2="6905" y2="{yy:.1f}" stroke="{col}" stroke-width="{sw}" stroke-opacity="{op}"{dash_attr}/>')
        if label:
            p.append(halo_text(lx_pos, yy - 12, label, anchor=l_anc, size=26, weight="600", fill=col))

    y_sea = y_of_z(0.0)
    wave_d = [f"M 955 {y_sea:.1f}"]
    for wx in range(955, 6905, 40):
        wy1 = y_sea - 5.5 * math.sin(wx * 0.045)
        wy2 = y_sea + 5.5 * math.cos(wx * 0.035)
        wave_d.append(f"Q {wx + 20} {wy1:.1f}, {wx + 40} {wy2:.1f}")
    p.append(f'<path d="{" ".join(wave_d)}" fill="none" stroke="#90E0EF" stroke-width="3.0" stroke-opacity="0.80"/>')
    p.append(
        halo_text(
            5490, y_sea + 36,
            "z = 0,0 km · MAR CEGO (180,0 bar · 286,0 K · ρ_gás = 17,85 kg/m³ · zero luz estelar)",
            anchor="end", size=26, weight="600", fill="#90E0EF"
        )
    )

    # ------------------------------------------------------------------------
    # 2. PAINEL ESQUERDO: SONDAGEM FÍSICA SINCRONIZADA C² (x = 85..955)
    # ------------------------------------------------------------------------
    p.append('<rect x="85" y="88" width="870" height="3532" rx="6" fill="#070C15" fill-opacity="0.92" stroke="#C9A86A" stroke-width="1.6" stroke-opacity="0.65"/>')
    p.append('<text x="114" y="138" font-family="Barlow Condensed" font-size="40" font-weight="700" letter-spacing="2" fill="#F4EFE6">PERFIL VERTICAL DA COLUNA</text>')
    p.append('<text x="114" y="172" font-family="JetBrains Mono" font-size="26" fill="#B8C0CC">Hidrostática real + Eddington cinza (z sincronizado)</text>')

    x_p0, x_p1 = 245.0, 915.0
    y_plot_top = 252.0
    pw = x_p1 - x_p0
    p.append(f'<rect x="{x_p0}" y="{y_plot_top}" width="{pw}" height="{3550 - y_plot_top}" fill="#0B1320" fill-opacity="0.78" stroke="#334155" stroke-width="1.2"/>')

    # Sombreado suave da região exosférica comprimida por asinh (acima de +228 km)
    y228 = y_of_z(228)
    p.append(f'<rect x="{x_p0}" y="{y_plot_top}" width="{pw}" height="{y228 - y_plot_top:.1f}" fill="#111C2D" fill-opacity="0.38"/>')
    p.append(f'<rect x="{x_p0}" y="{y_sea:.1f}" width="{pw}" height="{3550 - y_sea:.1f}" fill="#0A2239" fill-opacity="0.68"/>')
    p.append(f'<line x1="{x_p0}" y1="{y_sea:.1f}" x2="{x_p1}" y2="{y_sea:.1f}" stroke="#90E0EF" stroke-width="2.2"/>')
    p.append(f'<line x1="{x_p0}" y1="{y_of_z(182):.1f}" x2="{x_p1}" y2="{y_of_z(182):.1f}" stroke="#8CE8F8" stroke-width="2.4"/>')
    p.append(f'<line x1="{x_p0}" y1="{y_of_z(142):.1f}" x2="{x_p1}" y2="{y_of_z(142):.1f}" stroke="#F26444" stroke-width="1.8" stroke-dasharray="6,6"/>')
    p.append(f'<line x1="{x_p0}" y1="{y228:.1f}" x2="{x_p1}" y2="{y228:.1f}" stroke="#E8B954" stroke-width="1.4" stroke-dasharray="4,6"/>')

    p.append('<text x="580" y="208" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FF8566">Temperatura T [K] →</text>')
    for t_tick in [50, 100, 150, 200, 250, 300]:
        xt = x_p0 + (t_tick / 320.0) * pw
        p.append(f'<line x1="{xt:.1f}" y1="{y_plot_top}" x2="{xt:.1f}" y2="3550" stroke="#1E293B" stroke-width="1.1"/>')
        p.append(f'<text x="{xt:.1f}" y="242" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#FF8566">{t_tick}</text>')

    # Eixo inferior de log10(P [bar]) estendido de -11 a +3,4 (14,4 décadas suaves!)
    p_min_log, p_span_log = -11.0, 14.4
    for lp_tick, lp_lbl in [(-10, "10⁻¹⁰"), (-7, "10⁻⁷"), (-4, "10⁻⁴"), (-1, "10⁻¹"), (1.5, "30"), (3.27, "1,9k")]:
        xp = x_p0 + ((lp_tick - p_min_log) / p_span_log) * pw
        p.append(f'<text x="{xp:.1f}" y="3584" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#E8B954">{lp_lbl}</text>')
    p.append('<text x="580" y="3614" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#E8B954">Pressão P [bar] (escala log₁₀)</text>')

    p.append('<text x="114" y="242" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#CBD5E1">z [km]</text>')
    z_ticks = [
        (4500, "+4.500"),
        (1000, "+1.000"),
        (420, "+420"),
        (287, "+287"),
        (228, "+228"),
        (182, "+182"),
        (142, "+142"),
        (100, "+100"),
        (50, "+50"),
        (0, "0,0"),
        (-11.2, "-11,2"),
    ]
    for zv, zlbl in z_ticks:
        yz = y_of_z(zv)
        if yz < y_plot_top:
            continue
        col_z = "#8CE8F8" if zv == 182 else ("#F26444" if zv == 142 else "#CBD5E1")
        p.append(f'<line x1="{x_p0 - 10}" y1="{yz:.1f}" x2="{x_p0}" y2="{yz:.1f}" stroke="{col_z}" stroke-width="2"/>')
        p.append(f'<text x="{x_p0 - 16}" y="{yz + 9:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="{col_z}">{zlbl}</text>')

    p.append(halo_text(x_p1 - 14, y_plot_top + 38, "z > +228 km: escala asinh", anchor="end", size=26, weight="500", fill="#94A3B8", halo="#0B1320"))

    t_pts, p_pts = [], []
    for row in reversed(model["ocean"]["profile"]):
        yy = y_of_z(row["z_km"])
        xt = x_p0 + (row["t_k"] / 320.0) * pw
        xp = x_p0 + ((math.log10(row["p_bar"]) - p_min_log) / p_span_log) * pw
        t_pts.append(f"{xt:.1f},{yy:.1f}")
        p_pts.append(f"{xp:.1f},{yy:.1f}")
    for row in model["atm_sampled"]:
        yy = y_of_z(row["z_km"])
        if yy < y_plot_top:
            continue
        xt = x_p0 + (row["t_k"] / 320.0) * pw
        lp = max(p_min_log, math.log10(max(row["p_bar"], 1e-11)))
        xp = x_p0 + ((lp - p_min_log) / p_span_log) * pw
        t_pts.append(f"{xt:.1f},{yy:.1f}")
        if row["p_bar"] > 1.2e-11:
            p_pts.append(f"{xp:.1f},{yy:.1f}")
    t_pts.append(f"{x_p0 + (60.0 / 320.0) * pw:.1f},{y_plot_top:.1f}")

    p.append(f'<polyline points="{" ".join(p_pts)}" fill="none" stroke="#E8B954" stroke-width="4.2" stroke-linejoin="round"/>')
    p.append(f'<polyline points="{" ".join(t_pts)}" fill="none" stroke="#FF7B54" stroke-width="4.8" stroke-linejoin="round"/>')

    y182 = y_of_z(182)
    xt_182 = x_p0 + (49.5 / 320.0) * pw
    p.append(f'<circle cx="{xt_182:.1f}" cy="{y182:.1f}" r="8" fill="#8CE8F8" stroke="#070C15" stroke-width="2.5"/>')
    p.append(halo_text(xt_182 + 16, y182 - 12, "T_ef = 49,5 K (τ=2/3)", size=26, weight="700", fill="#8CE8F8", halo="#0B1320"))

    xt_228 = x_p0 + (41.61 / 320.0) * pw
    p.append(f'<circle cx="{xt_228:.1f}" cy="{y228:.1f}" r="7" fill="#FFD166"/>')
    p.append(halo_text(xt_228 + 16, y228 - 12, "T_pele = 41,6 K", size=26, weight="600", fill="#FFD166", halo="#0B1320"))

    y142 = y_of_z(142)
    xt_142 = x_p0 + (132.5 / 320.0) * pw
    p.append(f'<circle cx="{xt_142:.1f}" cy="{y142:.1f}" r="8" fill="#F26444"/>')
    p.append(halo_text(xt_142 - 14, y142 + 40, "Inversão Orto-Para", anchor="start", size=26, weight="700", fill="#FF8566", halo="#0B1320"))

    xt_0 = x_p0 + (286.0 / 320.0) * pw
    p.append(f'<circle cx="{xt_0:.1f}" cy="{y_sea:.1f}" r="8" fill="#90E0EF"/>')
    p.append(halo_text(x_p0 + 18, y_sea - 16, "Mar Cego: 286 K · 180 bar", size=26, weight="600", fill="#90E0EF", halo="#0B1320"))
    p.append(halo_text(x_p0 + 18, 3526, "Furna: 1.863 bar (plumas 648 K)", size=26, weight="600", fill="#FF9F1C", halo="#0A2239"))

    # ------------------------------------------------------------------------
    # 3A. NOVO DIAGRAMA CENTRO-ESQUERDO: CUNHA INTERNA DE ÉREBO & LIMIAR DO GELO VI
    #     Caixa: x = 1025..2235, y = 1045..1875 (largura 1210, altura 830)
    # ------------------------------------------------------------------------
    p.append('<rect x="1025" y="1045" width="1210" height="830" rx="8" fill="#070C16" fill-opacity="0.88" stroke="#C9A86A" stroke-width="1.6" stroke-opacity="0.68"/>')
    p.append('<text x="1058" y="1096" font-family="Barlow Condensed" font-size="38" font-weight="700" letter-spacing="1.8" fill="#56CFE1">INTERIOR DE ÉREBO &amp; AUSÊNCIA DE BARREIRA DE GELO VI</text>')
    p.append('<text x="1058" y="1132" font-family="JetBrains Mono" font-size="26" fill="#CBD5E1">Por que o oceano de 11,2 km toca rocha viva sem selo de gelo</text>')

    # Esquerda da caixa (x = 1065..1545): Cunha radial do centro (r=0) ao topo atmosférico (R_p = 8.410 km)
    w_tip_x, w_tip_y = 1265.0, 1795.0
    r_w = 575.0
    ang_l, ang_r = math.radians(-111.0), math.radians(-69.0)
    def wedge_arc(frac_r: float) -> str:
        rr = r_w * frac_r
        x1 = w_tip_x + rr * math.cos(ang_l)
        y1 = w_tip_y + rr * math.sin(ang_l)
        x2 = w_tip_x + rr * math.cos(ang_r)
        y2 = w_tip_y + rr * math.sin(ang_r)
        return f"M {w_tip_x:.1f} {w_tip_y:.1f} L {x1:.1f} {y1:.1f} A {rr:.1f} {rr:.1f} 0 0 1 {x2:.1f} {y2:.1f} Z"

    # Camadas concêntricas da cunha (de fora para dentro)
    p.append(f'<path d="{wedge_arc(1.00)}" fill="#56CFE1" fill-opacity="0.28" stroke="#8CE8F8" stroke-width="2.2"/>')  # Atmosfera H2
    p.append(f'<path d="{wedge_arc(0.955)}" fill="#0D3B66" stroke="#90E0EF" stroke-width="2.0"/>')                      # Oceano líquido 11,2 km (ampliado p/ visibilidade)
    p.append(f'<path d="{wedge_arc(0.905)}" fill="#3B241E" stroke="#E8B954" stroke-width="2.0"/>')                      # Manto silicático radiogênico (302,2 TW)
    p.append(f'<path d="{wedge_arc(0.490)}" fill="#D95D39" stroke="#FFD166" stroke-width="2.2"/>')                      # Núcleo externo Fe-Ni líquido
    p.append(f'<path d="{wedge_arc(0.260)}" fill="#FFD166" stroke="#FFF3C4" stroke-width="1.8"/>')                      # Núcleo interno sólido (6.100 K)

    # Rótulos das camadas da cunha
    p.append('<text x="1265" y="1838" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFD166">r = 0 (6.100 K · 690 GPa)</text>')
    p.append(halo_text(1265, 1658, "Núcleo Fe-Ni", anchor="middle", size=26, weight="700", fill="#FFF3C4", halo="#7A2815"))
    p.append(halo_text(1265, 1468, "Manto (302 TW)", anchor="middle", size=26, weight="700", fill="#FFD166", halo="#261714"))
    p.append(halo_text(1265, 1296, "Oceano 11,2 km", anchor="middle", size=26, weight="700", fill="#90E0EF", halo="#091E36"))
    p.append(halo_text(1265, 1205, "Cobertor H₂ 180 bar", anchor="middle", size=26, weight="700", fill="#8CE8F8", halo="#070C16"))

    # Direita da caixa (x = 1560..2195, y = 1195..1815): Diagrama de Fase P-T da Água (Líquido vs. Gelo VI)
    px0, px1, py0, py1 = 1645.0, 2185.0, 1215.0, 1675.0
    ppw, pph = px1 - px0, py1 - py0
    p.append('<text x="1915" y="1192" text-anchor="middle" font-family="Barlow Condensed" font-size="32" font-weight="700" fill="#F4EFE6">DIAGRAMA DE FASE H₂O (250–350 K)</text>')
    p.append(f'<rect x="{px0}" y="{py0}" width="{ppw}" height="{pph}" fill="#0B1524" stroke="#334155" stroke-width="1.4"/>')

    # Região superior: Gelo VI tetragonal de alta pressão (P > 0,82 GPa = 8.200 bar)
    y_ice6 = py1 - (0.68) * pph  # 0,82 GPa na escala log de 0,01 a 3,0 GPa
    p.append(f'<rect x="{px0}" y="{py0}" width="{ppw}" height="{y_ice6 - py0:.1f}" fill="#3B82F6" fill-opacity="0.18"/>')
    p.append(f'<line x1="{px0}" y1="{y_ice6:.1f}" x2="{px1}" y2="{y_ice6:.1f}" stroke="#8CE8F8" stroke-width="2.8" stroke-dasharray="9,6"/>')
    p.append(f'<text x="{px0 + 18}" y="{y_ice6 - 14:.1f}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#8CE8F8">Gelo VI (&gt; 0,82 GPa / 55 km)</text>')

    # Região inferior: Água líquida em contato direto com basalto
    p.append(f'<rect x="{px0}" y="{y_ice6:.1f}" width="{ppw}" height="{py1 - y_ice6:.1f}" fill="#52B788" fill-opacity="0.14"/>')
    # Ponto exato da Fossa de Furna (288,5 K, 0,1863 GPa = 1.863 bar) e Superfície (286 K, 0,018 GPa)
    xf_pt = px0 + ((288.5 - 250.0) / 100.0) * ppw
    yf_pt = py1 - (0.42) * pph
    xs_pt = px0 + ((286.0 - 250.0) / 100.0) * ppw
    ys_pt = py1 - (0.12) * pph
    p.append(f'<line x1="{xs_pt:.1f}" y1="{ys_pt:.1f}" x2="{xf_pt:.1f}" y2="{yf_pt:.1f}" stroke="#FFD166" stroke-width="4.5"/>')
    p.append(f'<circle cx="{xf_pt:.1f}" cy="{yf_pt:.1f}" r="9" fill="#FF7B47" stroke="#FFF3C4" stroke-width="2.5"/>')
    p.append(f'<circle cx="{xs_pt:.1f}" cy="{ys_pt:.1f}" r="8" fill="#90E0EF" stroke="#070C16" stroke-width="2"/>')
    p.append(f'<text x="{xf_pt + 18:.1f}" y="{yf_pt + 8:.1f}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFD166">Furna: 0,186 GPa</text>')
    p.append(f'<text x="{xs_pt + 18:.1f}" y="{ys_pt + 6:.1f}" font-family="JetBrains Mono" font-size="26" fill="#90E0EF">Mar Cego: 0,018 GPa</text>')

    for p_lbl, yp_f in [("3 GPa", 0.92), ("0,82", 0.68), ("0,19", 0.42), ("0,01", 0.06)]:
        yy_p = py1 - yp_f * pph
        p.append(f'<text x="{px0 - 12}" y="{yy_p + 9:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="26" fill="#CBD5E1">{p_lbl}</text>')
    p.append('<text x="1915" y="1722" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">T: 250–350 K (4,4× abaixo do Gelo VI)</text>')
    p.append('<text x="1915" y="1772" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#74C69D">✓ Basalto livre de gelo → fontes minerais</text>')

    # ------------------------------------------------------------------------
    # 3B. DIAGRAMA SUPERIOR-DIREITO: ESFERA DE HILL GALÁCTICA & ELIPSE DE 247 ANOS
    # ------------------------------------------------------------------------
    p.append('<rect x="3830" y="105" width="1385" height="730" rx="8" fill="#070C16" fill-opacity="0.90" stroke="#C9A86A" stroke-width="1.6" stroke-opacity="0.72"/>')
    p.append('<text x="3864" y="156" font-family="Barlow Condensed" font-size="38" font-weight="700" letter-spacing="2" fill="#E8B954">POR QUE ESTA ÓRBITA SÓ EXISTE SEM ESTRELA</text>')
    p.append('<text x="3864" y="192" font-family="JetBrains Mono" font-size="26" fill="#CBD5E1">Esfera de Hill na maré da Via Láctea (R_gal = 8,2 kpc) vs. planeta com sol a 1 UA</text>')

    ocx, ocy = 4170.0, 515.0
    p.append(f'<circle cx="{ocx}" cy="{ocy}" r="250" fill="#0D1B2A" fill-opacity="0.45" stroke="#56CFE1" stroke-width="2.0" stroke-dasharray="8,6"/>')
    p.append(f'<text x="{ocx}" y="{ocy - 264}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#56CFE1">R_Hill Galáctico = 5.033 UA</text>')

    fx, fy = 3982.0, 515.0
    ell_cx, ell_cy = 4180.0, 515.0
    ell_rx, ell_ry = 206.0, 86.0
    p.append(f'<ellipse cx="{ell_cx}" cy="{ell_cy}" rx="{ell_rx}" ry="{ell_ry}" fill="#E8B954" fill-opacity="0.08" stroke="#FFD166" stroke-width="3.2"/>')

    p.append(f'<circle cx="{fx}" cy="{fy}" r="22" fill="#F26444" fill-opacity="0.22" stroke="#F26444" stroke-width="2.2"/>')
    p.append(f'<circle cx="{fx}" cy="{fy}" r="7" fill="#90E0EF" stroke="#F4EFE6" stroke-width="2"/>')
    # Linha vermelha termina em fy + 114 = 629, 18 px acima do topo do texto em y = 666!
    p.append(f'<line x1="{fx}" y1="{fy + 22}" x2="{fx + 10}" y2="{fy + 162}" stroke="#F26444" stroke-width="1.8"/>')
    p.append(f'<text x="{fx - 68}" y="{fy + 194}" font-family="JetBrains Mono" font-size="26" fill="#F26444">Com Sol (1 UA):</text>')
    p.append(f'<text x="{fx - 68}" y="{fy + 226}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#F26444">R_Hill = 0,0136 UA</text>')

    ax_pt = ell_cx + ell_rx
    p.append(f'<circle cx="{ax_pt}" cy="{fy}" r="7" fill="#FFD166"/>')
    p.append(f'<line x1="{ax_pt}" y1="{fy - 8}" x2="{ell_cx + 40}" y2="{fy - 112}" stroke="#FFD166" stroke-width="1.6"/>')
    p.append(f'<text x="{ell_cx + 35}" y="{fy - 148}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFD166">Apogeu: 1,542 UA</text>')
    p.append(f'<text x="{ell_cx + 35}" y="{fy - 118}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#F4EFE6">v_a = 0,575 m/s</text>')

    orb_stats = [
        ("SEMI-EIXO MAIOR (a)", "0,7709 UA (115,32 Mkm)", "#F4EFE6"),
        ("PERÍODO KEPLERIANO", "247,00 anos julianos", "#FFD166"),
        ("EXCENTRICIDADE (e)", "0,9999234 (quase parabólica)", "#56CFE1"),
        ("JANELA CISPLANETÁRIA", f"38,0 min (h ≤ {int(orb['h_window_38m_km']):,} km)".replace(",", "."), "#90E0EF"),
        ("ENERGIA DE LIGAÇÃO", "−4.321 J/kg (0,3 m/s do escape)", "#FF8566"),
        ("FATOR HILL SEM SOL", "370.679× maior que a 1 UA", "#74C69D"),
    ]
    sy_orb = 252
    for k_lbl, v_lbl, v_col in orb_stats:
        p.append(f'<text x="4505" y="{sy_orb}" font-family="Barlow Condensed" font-size="28" font-weight="600" letter-spacing="1.2" fill="#94A3B8">{k_lbl}</text>')
        p.append(f'<text x="4505" y="{sy_orb + 34}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="{v_col}">{v_lbl}</text>')
        sy_orb += 94

    # ------------------------------------------------------------------------
    # 4. ILUSTRAÇÕES ARQUITETÔNICAS, ASTROMÉTRICAS E EM VOO NO PANORAMA
    # ------------------------------------------------------------------------
    for cx_ch, h_ch in [(1120, 78), (1170, 106), (1420, 94), (1475, 70)]:
        p.append(f'<polygon points="{cx_ch-24},3565 {cx_ch-9},{3565-h_ch} {cx_ch+9},{3565-h_ch} {cx_ch+24},3565" fill="#1E1B18" stroke="#FF7B47" stroke-width="1.6"/>')
        p.append(f'<circle cx="{cx_ch}" cy="{3565-h_ch-12}" r="15" fill="#FF7B47" fill-opacity="0.38"/>')
    for dx_d, rw_d, rh_d in [(1240, 54, 34), (1315, 74, 48), (1380, 44, 28)]:
        p.append(f'<path d="M {dx_d-rw_d} 3560 A {rw_d} {rh_d} 0 0 1 {dx_d+rw_d} 3560 Z" fill="#16283A" stroke="#FFD166" stroke-width="2.5"/>')
        p.append(f'<line x1="{dx_d-rw_d+12}" y1="3552" x2="{dx_d+rw_d-12}" y2="3552" stroke="#FFD166" stroke-width="2" stroke-dasharray="6,5"/>')
    p.append(halo_text(1045, 3604, "FOSSA DE FURNA (−11,2 km · 1.863 bar · 14.200 habitantes)", size=27, weight="700", fill="#FFD166"))

    # Retículo Astrométrico do SOL a 19,4 anos-luz (x = 3480, y = 1365)
    sol_x, sol_y = 3480.0, 1365.0
    p.append(f'<circle cx="{sol_x}" cy="{sol_y}" r="36" fill="none" stroke="#FFD166" stroke-width="1.8" stroke-dasharray="6,5"/>')
    p.append(f'<line x1="{sol_x - 52}" y1="{sol_y}" x2="{sol_x - 16}" y2="{sol_y}" stroke="#FFD166" stroke-width="2"/>')
    p.append(f'<line x1="{sol_x + 16}" y1="{sol_y}" x2="{sol_x + 52}" y2="{sol_y}" stroke="#FFD166" stroke-width="2"/>')
    p.append(f'<line x1="{sol_x}" y1="{sol_y - 52}" x2="{sol_x}" y2="{sol_y - 16}" stroke="#FFD166" stroke-width="2"/>')
    p.append(f'<line x1="{sol_x}" y1="{sol_y + 16}" x2="{sol_x}" y2="{sol_y + 52}" stroke="#FFD166" stroke-width="2"/>')
    p.append(f'<circle cx="{sol_x}" cy="{sol_y}" r="6.5" fill="#FFE699" filter="url(#softGlow)"/>')
    p.append(halo_text(sol_x - 64, sol_y - 10, "SOL (G2V · d = 19,4 al / 5,95 pc)", anchor="end", size=27, weight="700", fill="#FFD166"))
    p.append(halo_text(sol_x - 64, sol_y + 24, "m_V = +3,70 mag · 1ª avistagem em 247 anos", anchor="end", size=26, weight="500", fill="#F4EFE6"))

    for lx_b in [2210, 2920]:
        yb = y_of_z(22.0)
        p.append(f'<polyline points="{lx_b},{yb-55} {lx_b-22},{yb-12} {lx_b+14},{yb-4} {lx_b-18},{yb+48}" fill="none" stroke="#FFD166" stroke-width="3.2" stroke-opacity="0.85"/>')

    # ------------------------------------------------------------------------
    # 5. ESPINHA DE TRAJETÓRIA-MASSA DE MINARD & VEÍCULOS EM VOO
    # ------------------------------------------------------------------------
    pts_s1 = cubic_bezier_points((1305, 3535), (1445, 3410), (1610, 3260), (1760, y_sea), 30)
    hw_s1 = [26.0 - 8.0 * (i / 30.0) for i in range(31)]
    p.append(variable_ribbon_svg(pts_s1, hw_s1, "url(#ribbonAscent)", 0.88, "#FFF3C4"))

    # Silhueta iluminada do Batiscafo Nereida subindo pelo abismo (x = 1525, y = 3340)
    p.append('<polygon points="1540,3322 1595,3255 1622,3285" fill="#90E0EF" fill-opacity="0.22"/>')
    p.append('<ellipse cx="1528" cy="3336" rx="22" ry="9" transform="rotate(-41 1528 3336)" fill="#16283A" stroke="#FFD166" stroke-width="2.2"/>')

    p.append(f'<path d="M 1760 {y_sea:.1f} Q 1835 {y_sea + 140:.1f}, 1865 3490" fill="none" stroke="#FF7B47" stroke-width="3.2" stroke-dasharray="8,7" stroke-opacity="0.85"/>')
    p.append(halo_text(1880, 3470, "−41,8 t casco Nereida", size=26, weight="600", fill="#FF9F1C"))

    pts_s2 = cubic_bezier_points((1760, y_sea), (2120, 2860), (2580, 2360), (3020, y_of_z(142)), 36)
    hw_s2 = [14.5 + 1.5 * (i / 36.0) for i in range(37)]
    p.append(variable_ribbon_svg(pts_s2, hw_s2, "#56CFE1", 0.78, "#E0FBFC"))

    # Ilustração da bolha em gota de alta pressão (+68 km, 0,23% inflada!) em (2335, 2688)
    yg_68 = y_of_z(68.0)
    xg_68 = 2335.0
    p.append(f'<path d="M {xg_68} {yg_68 - 64:.1f} C {xg_68 + 20} {yg_68 - 54:.1f}, {xg_68 + 16} {yg_68 - 22:.1f}, {xg_68} {yg_68 - 6:.1f} C {xg_68 - 16} {yg_68 - 22:.1f}, {xg_68 - 20} {yg_68 - 54:.1f}, {xg_68} {yg_68 - 64:.1f} Z" fill="#FFF3C4" fill-opacity="0.78" stroke="#56CFE1" stroke-width="2.2"/>')
    p.append(f'<circle cx="{xg_68}" cy="{yg_68 + 12:.1f}" r="6" fill="#FFD166"/>')
    p.append(halo_text(xg_68 + 28, yg_68 - 30, f"Gota a 62 bar ({veh['inflated_frac_68_pct']:.2f}% do vol. final)".replace(".", ","), size=26, weight="600", fill="#90E0EF"))

    yst = y_of_z(142)
    pts_s3 = [(3020 + (620 * i / 20.0), yst + 6.0 * math.sin(i * 0.6)) for i in range(21)]
    hw_s3 = [16.5] * 21
    p.append(variable_ribbon_svg(pts_s3, hw_s3, "#F26444", 0.88, "#FFD166"))
    for fx_ice in range(3080, 3600, 85):
        p.append(f'<circle cx="{fx_ice}" cy="{yst - 22:.1f}" r="4" fill="#E0FBFC" fill-opacity="0.85"/>')
    p.append(halo_text(3330, yst + 48, "63 min de estol (+1.180 kg geada CH₄)", anchor="middle", size=26, weight="700", fill="#FF8566"))

    p.append(f'<path d="M 3640 {yst:.1f} Q 3745 2640, 3815 {y_sea:.1f}" fill="none" stroke="#F26444" stroke-width="3.2" stroke-dasharray="9,7"/>')
    p.append(halo_text(3725, 2945, "Alijamento: −1.420 kg (berço)", anchor="end", size=26, weight="600", fill="#FF8566"))

    pts_s4 = cubic_bezier_points((3640, yst), (3920, 2110), (4240, 1860), (4660, y_of_z(228)), 32)
    hw_s4 = [13.5] * 33
    p.append(variable_ribbon_svg(pts_s4, hw_s4, "#FFD166", 0.90, "#FFF3C4"))

    yc = y_of_z(228)
    p.append(f'<polygon points="4660,{yc+48:.1f} 5340,125 5520,185" fill="url(#lidarCone)" stroke="#74C69D" stroke-width="1.4" stroke-dasharray="8,6"/>')
    p.append(
        halo_text(
            5095, 845, "Feixe Lidar 1,06 µm (31.800 km)",
            size=26, weight="700", fill="#74C69D",
            extra='transform="rotate(-61 5095 845)"'
        )
    )

    p.append(f'<circle cx="4660" cy="{yc - 48:.1f}" r="56" fill="url(#claraboiaSphere)" stroke="#FFF3C4" stroke-width="2.6"/>')
    for merid in [-34, -17, 0, 17, 34]:
        rx_m = abs(merid) * 1.45 + 2
        p.append(f'<ellipse cx="4660" cy="{yc - 48:.1f}" rx="{min(54, rx_m):.1f}" ry="56" fill="none" stroke="#FFF3C4" stroke-width="1.0" stroke-opacity="0.40"/>')
    p.append(f'<line x1="4642" y1="{yc + 6:.1f}" x2="4654" y2="{yc + 44:.1f}" stroke="#E8B954" stroke-width="2.2"/>')
    p.append(f'<line x1="4678" y1="{yc + 6:.1f}" x2="4666" y2="{yc + 44:.1f}" stroke="#E8B954" stroke-width="2.2"/>')
    p.append(f'<circle cx="4660" cy="{yc + 52:.1f}" r="11" fill="#F4EFE6" stroke="#E8B954" stroke-width="2.5"/>')
    p.append(halo_text(4585, yc - 58, f"Ø {veh['diam_envelope_m']:.1f} m (100% inflado)".replace(".", ","), anchor="end", size=26, weight="700", fill="#FFF3C4"))

    p.append(f'<path d="M 4660 {yc + 62:.1f} C 5060 2020, 5480 2620, 5820 {y_sea:.1f}" fill="none" stroke="#90E0EF" stroke-width="3.6" stroke-dasharray="12,7"/>')
    p.append(halo_text(5380, 2410, "Descida em parafoil (gôndola)", size=26, weight="600", fill="#90E0EF", extra='transform="rotate(49 5380 2410)"'))
    p.append(f'<circle cx="5820" cy="{y_sea:.1f}" r="11" fill="#90E0EF" stroke="#070C15" stroke-width="2.5"/>')
    p.append(halo_text(5820, y_sea - 24, "Amerissagem Gôndola (Helena &amp; Tomás)", anchor="middle", size=26, weight="700", fill="#90E0EF"))

    y_sep = y_of_z(680)
    pts_s5 = cubic_bezier_points((4660, yc + 48), (4860, 1380), (5050, 1120), (5225, y_sep), 28)
    hw_s5 = [10.5 - 4.2 * (i / 28.0) for i in range(29)]
    p.append(variable_ribbon_svg(pts_s5, hw_s5, "url(#ribbonRocket)", 0.95, "#FFFFFF"))
    p.append(f'<circle cx="5225" cy="{y_sep:.1f}" r="9" fill="#FFD166" stroke="#070C15" stroke-width="2.5"/>')
    p.append(halo_text(5248, y_sep + 8, "Sep. NTR Prometeu (+680 km · 8,9 km/s)", size=26, weight="700", fill="#FFD166"))

    y_int = y_of_z(5800)
    pts_s6 = cubic_bezier_points((5225, y_sep), (5380, 610), (5520, 390), (5680, y_int), 28)
    hw_s6 = [5.8 - 2.6 * (i / 28.0) for i in range(29)]
    p.append(variable_ribbon_svg(pts_s6, hw_s6, "#FFF3C4", 0.95))

    # ------------------------------------------------------------------------
    # 6. ARCO KEPLERIANO DO ANEL MNEMOSINE & REENTRADA DE AEROCAPTURA DE LÁZARO
    # ------------------------------------------------------------------------
    y_peri = y_of_z(420)
    p.append(
        f'<path d="M 5260 112 Q 5480 158, 5680 {y_int:.1f} C 5940 350, 6140 {y_peri:.1f}, 6340 {y_peri:.1f} '
        f'Q 6630 {y_peri:.1f}, 6895 620" fill="none" stroke="#90E0EF" stroke-width="5.0" stroke-opacity="0.88"/>'
    )
    # Rótulo inbound posicionado ACIMA da curva em y = 96 (zero cruzamento!)
    p.append(halo_text(5355, 96, "↘ Anel Mnemosine inbound (4,2 K · mudo)", size=26, weight="700", fill="#90E0EF"))
    p.append(f'<circle cx="6340" cy="{y_peri:.1f}" r="11" fill="#90E0EF" stroke="#070C15" stroke-width="3"/>')
    p.append(halo_text(6340, y_peri + 44, "PERIGEU +420 km (15.023 m/s)", anchor="middle", size=26, weight="700", fill="#90E0EF"))
    p.append(halo_text(6880, 602, "Retorno ao escuro (247 anos) ↗", anchor="end", size=26, weight="600", fill="#90E0EF"))

    p.append(f'<circle cx="5680" cy="{y_int:.1f}" r="26" fill="#FFD166" fill-opacity="0.25" stroke="#FFD166" stroke-width="2.5"/>')
    p.append(f'<circle cx="5680" cy="{y_int:.1f}" r="10" fill="#FFF3C4"/>')
    p.append(f'<ellipse cx="5632" cy="{y_int - 28:.1f}" rx="34" ry="13" transform="rotate(24 5632 {y_int - 28:.1f})" fill="none" stroke="#E0FBFC" stroke-width="4.2"/>')
    p.append(f'<circle cx="5632" cy="{y_int - 28:.1f}" r="6" fill="#52B788"/>')

    y_aero = y_of_z(287)
    y_pkh = y_of_z(277)
    pts_reentry = (
        cubic_bezier_points((5680, y_int), (5850, 560), (5980, 1020), (6090, y_aero), 22)
        + cubic_bezier_points((6090, y_aero), (6180, y_pkh + 14), (6320, y_pkh - 6), (6450, y_of_z(182)), 20)[1:]
        + cubic_bezier_points((6450, y_of_z(182)), (6545, 2380), (6580, 2780), (6600, y_sea), 20)[1:]
    )
    hw_reentry = [3.8 + 11.5 * math.exp(-((idx_r - 30) / 9.0) ** 2) for idx_r in range(len(pts_reentry))]
    p.append(variable_ribbon_svg(pts_reentry, hw_reentry, "url(#reentryPlasma)", 0.94))

    # Arco luminoso de onda de choque de plasma em torno do ponto de pico térmico!
    p.append(f'<path d="M 6175 {y_pkh - 22:.1f} Q 6226 {y_pkh + 4:.1f}, 6186 {y_pkh + 28:.1f}" fill="none" stroke="#FFF3C4" stroke-width="4.0" filter="url(#softGlow)"/>')
    p.append(f'<circle cx="6195" cy="{y_pkh:.1f}" r="10" fill="#FF5E3A" stroke="#FFF3C4" stroke-width="2.5"/>')
    p.append(f'<line x1="6035" y1="{y_pkh:.1f}" x2="6180" y2="{y_pkh:.1f}" stroke="#FF8566" stroke-width="2"/>')
    p.append(
        halo_text(
            6022, y_pkh + 8,
            f"Pico de Plasma: {orb['q_heat_mw_m2']:.1f} MW/m² · {orb['decel_peak_g']:.1f} g (+{orb['z_peak_heat_km']} km)".replace(".", ","),
            anchor="end", size=26, weight="700", fill="#FF8566"
        )
    )

    yp_chute = y_of_z(48.0)
    p.append(f'<path d="M 6546 {yp_chute - 26:.1f} A 34 28 0 0 1 6610 {yp_chute - 26:.1f}" fill="#52B788" fill-opacity="0.48" stroke="#74C69D" stroke-width="3"/>')
    p.append(f'<line x1="6546" y1="{yp_chute - 26:.1f}" x2="6578" y2="{yp_chute + 10:.1f}" stroke="#F4EFE6" stroke-width="1.6"/>')
    p.append(f'<line x1="6610" y1="{yp_chute - 26:.1f}" x2="6578" y2="{yp_chute + 10:.1f}" stroke="#F4EFE6" stroke-width="1.6"/>')
    p.append(f'<circle cx="6578" cy="{yp_chute + 14:.1f}" r="7" fill="#52B788" stroke="#FFF3C4" stroke-width="2"/>')
    p.append(halo_text(6528, yp_chute - 4, "Paraquedas DGB (+48 km)", anchor="end", size=26, weight="600", fill="#74C69D"))

    p.append(f'<polygon points="6600,{y_sea:.1f} 6470,3510 6730,3510" fill="#52B788" fill-opacity="0.16"/>')
    for r_son in [45, 85, 125]:
        p.append(f'<path d="M {6600-r_son*0.6:.1f} {y_sea+r_son*2.2:.1f} Q 6600 {y_sea+r_son*1.8:.1f}, {6600+r_son*0.6:.1f} {y_sea+r_son*2.2:.1f}" fill="none" stroke="#52B788" stroke-width="1.8" stroke-opacity="0.5"/>')
    p.append(f'<circle cx="6600" cy="{y_sea:.1f}" r="14" fill="#52B788" stroke="#FFF3C4" stroke-width="3"/>')
    p.append(halo_text(6600, y_sea + 68, "COFRE LÁZARO SALVO", anchor="middle", size=27, weight="700", fill="#74C69D"))
    p.append(halo_text(6600, y_sea + 102, "380 kg · 4.820 espécies (T + 01h 42m)", anchor="middle", size=26, weight="500", fill="#F4EFE6"))

    nodes = [
        (1305, 3535, "1", "#FF7B47"),
        (1760, y_sea, "2", "#90E0EF"),
        (3020, yst, "3", "#F26444"),
        (3640, yst, "4", "#FFD166"),
        (4160, y_of_z(182), "5", "#8CE8F8"),
        (4660, yc + 48, "6", "#FFD166"),
        (5680, y_int, "7", "#FFF3C4"),
        (6600, y_sea, "8", "#52B788"),
    ]
    for nx, ny, n_txt, n_col in nodes:
        p.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="22" fill="#070C15" stroke="{n_col}" stroke-width="3.2"/>')
        p.append(f'<text x="{nx:.1f}" y="{ny + 9:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="800" fill="{n_col}">{n_txt}</text>')

    p.append('<line x1="60" y1="58" x2="6940" y2="58" stroke="#C9A86A" stroke-width="1.8" stroke-opacity="0.75"/>')
    for rx_t, t_lbl in [
        (1305, "T − 22h 00m · Partida Furna"),
        (1820, "T − 16h 40m · Emersão"),
        (3020, "T − 03h 15m · Estol +142 km"),
        (4040, "T − 01h 18m · 1ª Luz Estelar"),
        (4720, "T − 00h 31m · Ignição NTR"),
        (5680, "T − 00h 18m · Captura Orbital"),
        (6600, "T + 01h 42m · Resgate no Mar Cego"),
    ]:
        p.append(f'<line x1="{rx_t}" y1="58" x2="{rx_t}" y2="76" stroke="#C9A86A" stroke-width="2"/>')
        p.append(f'<text x="{rx_t}" y="44" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#C9A86A">{t_lbl}</text>')

    p.append("</svg>")
    return "\n".join(p)
