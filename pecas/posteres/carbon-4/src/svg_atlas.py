#!/usr/bin/env python3
"""
Gera a Prancha Técnica Inferior (Atlas de Engenharia e Astrofísica) em SVG 1:1
para a faixa inferior do pôster: <svg id="atlas-svg" width="7000" height="1310">
posicionada em top = 3640 px (cobrindo y = 3640..4950).

Versão revisada com:
  - Cortes técnicos detalhados de engenharia aeroespacial/oceânica para os 4 estágios;
  - Faixa de comparação de silhuetas na MESMA escala métrica real (129,7 m vs 22 m vs 21,4 m vs 16,8 m);
  - Equações governantes com g_⊕ explícito e sinal algébrico exato em Δv_⊥ = −113,1 m/s.
"""

from __future__ import annotations
import math


def build_atlas_svg(model: dict) -> str:
    v = model["vehicles"]
    rtg = model["rtg"]
    orb = model["orbit"]

    s: list[str] = []
    s.append('<svg id="atlas-svg" width="7000" height="1310" viewBox="0 0 7000 1310" xmlns="http://www.w3.org/2000/svg">')

    s.append('<line x1="60" y1="12" x2="6940" y2="12" stroke="#C9A86A" stroke-width="2.4" stroke-opacity="0.85"/>')
    s.append('<line x1="60" y1="1268" x2="6940" y2="1268" stroke="#C9A86A" stroke-width="1.8" stroke-opacity="0.75"/>')

    # ========================================================================
    # MÓDULO A (x = 85..2235, y = 32..1250)
    # ========================================================================
    s.append('<rect x="85" y="32" width="2150" height="1218" rx="8" fill="#080E18" fill-opacity="0.95" stroke="#334155" stroke-width="1.6"/>')
    s.append('<text x="120" y="82" font-family="Barlow Condensed" font-size="40" font-weight="700" letter-spacing="2" fill="#E8B954">I · ARQUITETURA DE QUATRO REGIMES &amp; CASCATA DE MASSA (159,5 : 1)</text>')
    s.append('<text x="120" y="116" font-family="JetBrains Mono" font-size="26" fill="#B8C0CC">Cortes internos detalhados + comparação em escala real unificada + cascata de 60.602 kg a 380 kg</text>')

    # Caixa de cortes detalhados (y = 138..706) + faixa de escala real unificada (y = 716..820)
    s.append('<rect x="120" y="138" width="2080" height="568" rx="4" fill="#0B1524" stroke="#1E293B" stroke-width="1.4"/>')
    for gx in range(220, 2200, 110):
        s.append(f'<line x1="{gx}" y1="138" x2="{gx}" y2="706" stroke="#132033" stroke-width="1"/>')
    for gy in range(218, 705, 95):
        s.append(f'<line x1="120" y1="{gy}" x2="2200" y2="{gy}" stroke="#132033" stroke-width="1"/>')

    for dx_sep in [640, 1160, 1680]:
        s.append(f'<line x1="{dx_sep}" y1="152" x2="{dx_sep}" y2="692" stroke="#334155" stroke-width="1.5" stroke-dasharray="6,6"/>')

    # --- Veículo 1: Batiscafo Abissal NEREIDA (x = 120..640, centro 380) ---
    s.append('<text x="380" y="180" text-anchor="middle" font-family="Barlow Condensed" font-size="34" font-weight="700" fill="#FF9F1C">1. BATISCAFO NEREIDA</text>')
    s.append('<text x="380" y="212" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">H = 21,4 m · ΔP = 1.863 bar</text>')
    # Casulo hidrodinâmico externo com cavernas estruturais Ti-6Al-4V
    s.append('<path d="M 380 236 C 446 282, 454 475, 428 588 L 332 588 C 306 475, 314 282, 380 236 Z" fill="#13263B" stroke="#FF9F1C" stroke-width="3"/>')
    for rib_y in [290, 340, 390, 440, 490, 540]:
        s.append(f'<line x1="322" y1="{rib_y}" x2="438" y2="{rib_y}" stroke="#FF9F1C" stroke-width="1" stroke-opacity="0.30"/>')
    # Casulo superior do aeróstato dobrado + blocos de espuma sintática Si3N4
    s.append('<path d="M 352 292 Q 380 258, 408 292 L 414 398 L 346 398 Z" fill="#1A3A5A" stroke="#56CFE1" stroke-width="2.2"/>')
    s.append('<rect x="338" y="408" width="36" height="82" rx="4" fill="#234463" stroke="#90E0EF" stroke-width="1.8"/>')
    s.append('<rect x="386" y="408" width="36" height="82" rx="4" fill="#234463" stroke="#90E0EF" stroke-width="1.8"/>')
    # Esfera da gôndola abrigada + silos magnéticos de granalha de ferro
    s.append('<circle cx="380" cy="518" r="24" fill="#2A1F1D" stroke="#FFD166" stroke-width="2.5"/>')
    s.append('<rect x="342" y="548" width="76" height="32" fill="#3B2318" stroke="#FF7B47" stroke-width="2"/>')
    # Propulsores carenados duplos + estabilizadores
    s.append('<polygon points="332,535 288,592 332,584" fill="#1E3A5F" stroke="#FF9F1C" stroke-width="2.2"/>')
    s.append('<polygon points="428,535 472,592 428,584" fill="#1E3A5F" stroke="#FF9F1C" stroke-width="2.2"/>')
    s.append('<rect x="296" y="566" width="22" height="24" rx="3" fill="#0B1524" stroke="#90E0EF" stroke-width="1.8"/>')
    s.append('<rect x="442" y="566" width="22" height="24" rx="3" fill="#0B1524" stroke="#90E0EF" stroke-width="1.8"/>')
    # Cota dimensional lateral
    s.append('<line x1="266" y1="236" x2="266" y2="588" stroke="#94A3B8" stroke-width="1.5"/>')
    s.append('<line x1="258" y1="236" x2="274" y2="236" stroke="#94A3B8" stroke-width="1.5"/>')
    s.append('<line x1="258" y1="588" x2="274" y2="588" stroke="#94A3B8" stroke-width="1.5"/>')
    s.append('<text x="380" y="642" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#F4EFE6">Espuma Si₃N₄ + lastro Fe</text>')
    s.append('<text x="380" y="678" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FF9F1C">Casco: 41.800 kg (z = 0)</text>')

    # --- Veículo 2: Termo-Aeróstato CLARABOIA (x = 640..1160, centro 900) ---
    s.append('<text x="900" y="180" text-anchor="middle" font-family="Barlow Condensed" font-size="34" font-weight="700" fill="#56CFE1">2. AERÓSTATO CLARABOIA</text>')
    s.append(f'<text x="900" y="212" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">D = {v["diam_envelope_m"]:.1f} m · 1,14×10⁶ m³</text>')
    # Envelope de parede dupla PBO-poliimida + válvula de ápice + fitas meridianas de boro-carbono
    s.append('<circle cx="900" cy="378" r="132" fill="#102A3F" stroke="#56CFE1" stroke-width="3.2"/>')
    s.append('<circle cx="900" cy="378" r="122" fill="none" stroke="#FFD166" stroke-width="1.5" stroke-dasharray="7,5"/>')
    s.append('<rect x="880" y="238" width="40" height="12" rx="3" fill="#FFD166"/>')
    for rx_rib in [38, 78, 108]:
        s.append(f'<ellipse cx="900" cy="378" rx="{rx_rib}" ry="132" fill="none" stroke="#56CFE1" stroke-width="1.2" stroke-opacity="0.38"/>')
    # Duto coaxial central de trocador de calor He/H2 vindo do reator
    s.append('<line x1="900" y1="510" x2="900" y2="310" stroke="#FF7B47" stroke-width="4" stroke-dasharray="6,4"/>')
    s.append('<rect x="794" y="340" width="212" height="74" rx="6" fill="#0B1524" fill-opacity="0.88" stroke="#56CFE1" stroke-width="1.2"/>')
    s.append('<text x="900" y="371" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFF3C4">H₂ puro · 645 K</text>')
    s.append('<text x="900" y="403" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#90E0EF">0,91 g/m³ int.</text>')
    # Cabos de suspensão + Gôndola c/ telescópio Lidar lateral 1,4 m + Foguete suspenso abaixo
    s.append('<line x1="864" y1="506" x2="886" y2="558" stroke="#E8B954" stroke-width="2.2"/>')
    s.append('<line x1="936" y1="506" x2="914" y2="558" stroke="#E8B954" stroke-width="2.2"/>')
    s.append('<circle cx="900" cy="570" r="18" fill="#1E293B" stroke="#FFD166" stroke-width="2.6"/>')
    s.append('<rect x="918" y="562" width="22" height="12" rx="2" fill="#0F2922" stroke="#74C69D" stroke-width="2"/>')
    s.append('<rect x="894" y="590" width="12" height="24" fill="#FFD166"/>')
    s.append('<text x="900" y="642" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#F4EFE6">PBO 3.680 kg · Gôndola 1,84 t</text>')
    s.append('<text x="900" y="678" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#56CFE1">Teto: +228 km (24,1 mbar)</text>')

    # --- Veículo 3: Conjunto NTR PROMETEU + Hidrolox ÍCARO (x = 1160..1680, centro 1420) ---
    s.append('<text x="1420" y="180" text-anchor="middle" font-family="Barlow Condensed" font-size="34" font-weight="700" fill="#FFD166">3. PROMETEU + ÍCARO</text>')
    s.append('<text x="1420" y="212" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">H = 16,8 m · Δv = 15,98 km/s</text>')
    # Colar de garras + retrofoguete sólido no topo (y = 236..276)
    s.append('<polygon points="1420,234 1456,274 1384,274" fill="#1E293B" stroke="#FFF3C4" stroke-width="2.4"/>')
    # Estágio IV Ícaro: tanque toroidal LOX + domo LH2 + motor expansor (y = 274..352)
    s.append('<rect x="1384" y="274" width="72" height="74" fill="#1B3248" stroke="#90E0EF" stroke-width="2.4"/>')
    s.append('<ellipse cx="1420" cy="298" rx="28" ry="14" fill="#0D2137" stroke="#8CE8F8" stroke-width="1.8"/>')
    s.append('<circle cx="1420" cy="328" r="13" fill="#2A445E" stroke="#FFD166" stroke-width="1.8"/>')
    # Treliça interestágio aberta (y = 348..368)
    s.append('<polyline points="1384,348 1402,368 1420,348 1438,368 1456,348" fill="none" stroke="#CBD5E1" stroke-width="1.8"/>')
    # Tanque criogênico LH2 de fibra de carbono c/ defletores anti-slosh (y = 368..505)
    s.append('<rect x="1370" y="368" width="100" height="136" rx="10" fill="#212D1E" stroke="#FFD166" stroke-width="2.8"/>')
    for by_b in [402, 436, 470]:
        s.append(f'<line x1="1376" y1="{by_b}" x2="1464" y2="{by_b}" stroke="#FFD166" stroke-width="1.4" stroke-dasharray="8,6"/>')
    # Escudo de sombra de hidreto de lítio + Núcleo NTR UC-ZrC 2.800 K c/ tambores refletores de Be (y = 504..552)
    s.append('<polygon points="1386,504 1454,504 1462,516 1378,516" fill="#475569"/>')
    s.append('<rect x="1380" y="516" width="80" height="42" fill="#4A1E1B" stroke="#FF7B47" stroke-width="2.8"/>')
    for px_core in [1396, 1412, 1428, 1444]:
        s.append(f'<line x1="{px_core}" y1="521" x2="{px_core}" y2="553" stroke="#FFD166" stroke-width="2.2"/>')
    # Tubeira carbono-carbono de alta razão de expansão (ε = 140:1, y = 558..608)
    s.append('<path d="M 1402 558 L 1438 558 Q 1460 582, 1468 608 L 1372 608 Q 1380 582, 1402 558 Z" fill="#1E1B18" stroke="#FFD166" stroke-width="2.5"/>')
    s.append('<text x="1420" y="642" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#F4EFE6">I_sp: 940 s NTR / 465 s H₂</text>')
    s.append(f'<text x="1420" y="678" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFD166">Massa úmida: {int(v["m_rocket_wet_kg"]):,} kg</text>'.replace(",", "."))

    # --- Veículo 4: ANEL MNEMOSINE & Cápsula COFRE LÁZARO (x = 1680..2200, centro 1940) ---
    s.append('<text x="1940" y="180" text-anchor="middle" font-family="Barlow Condensed" font-size="34" font-weight="700" fill="#74C69D">4. MNEMOSINE &amp; LÁZARO</text>')
    s.append('<text x="1940" y="212" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">Anel Ø 22 m · Cofre Ø 1,68 m</text>')
    # Toro estrutural com 6 raios tensores + 4 aletas radiadoras RTG Pu-238 (cy = 318)
    s.append('<ellipse cx="1940" cy="316" rx="122" ry="48" fill="none" stroke="#90E0EF" stroke-width="10" stroke-opacity="0.40"/>')
    s.append('<ellipse cx="1940" cy="316" rx="122" ry="48" fill="none" stroke="#E0FBFC" stroke-width="2.4"/>')
    for ang_sp in [0, 60, 120, 180, 240, 300]:
        rad_s = math.radians(ang_sp)
        s.append(f'<line x1="1940" y1="316" x2="{1940 + 118*math.cos(rad_s):.1f}" y2="{316 + 45*math.sin(rad_s):.1f}" stroke="#90E0EF" stroke-width="1.6"/>')
    # Aletas radiadoras RTG nas extremidades
    s.append('<rect x="1792" y="308" width="24" height="16" fill="#3B1D1E" stroke="#F26444" stroke-width="1.8"/>')
    s.append('<rect x="2064" y="308" width="24" height="16" fill="#3B1D1E" stroke="#F26444" stroke-width="1.8"/>')
    s.append('<circle cx="1940" cy="316" r="19" fill="#132A1E" stroke="#74C69D" stroke-width="2.8"/>')
    # Corte ampliado da Cápsula Rombuda Cofre Lázaro (cy = 495, L/D = 0,32, carrossel de sementes + escudo C-fenólico)
    s.append('<path d="M 1848 525 L 1898 432 L 1982 432 L 2032 525 Q 1940 582, 1848 525 Z" fill="#163024" stroke="#74C69D" stroke-width="3.2"/>')
    s.append('<path d="M 1848 525 Q 1940 588, 2032 525" fill="none" stroke="#FF7B47" stroke-width="7.5"/>')
    # Carrossel criogênico a 4,2 K com 6 câmaras de sementes + lastro excêntrico de tungstênio (L/D = 0,32)
    s.append('<circle cx="1940" cy="496" r="28" fill="#0B1914" stroke="#FFF3C4" stroke-width="2.2"/>')
    for ang_v in range(0, 360, 60):
        rv = math.radians(ang_v)
        s.append(f'<circle cx="{1940 + 15*math.cos(rv):.1f}" cy="{496 + 15*math.sin(rv):.1f}" r="4.5" fill="#74C69D"/>')
    s.append('<rect x="1868" y="512" width="22" height="10" rx="2" fill="#FFD166"/>')
    s.append('<text x="1940" y="642" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#F4EFE6">Escudo 210 kg · Colar 109 kg</text>')
    s.append('<text x="1940" y="678" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#74C69D">Núcleo Lázaro: 380 kg (4,2 K)</text>')

    # --- FAIXA DE COMPARAÇÃO EM ESCALA MÉTRICA REAL UNIFICADA (y = 718..820, 1 m = 0,72 px!) ---
    s.append('<rect x="120" y="718" width="2080" height="98" rx="4" fill="#09121E" stroke="#334155" stroke-width="1.2"/>')
    s.append('<text x="144" y="756" font-family="Barlow Condensed" font-size="30" font-weight="700" letter-spacing="1.2" fill="#90E0EF">ESCALA REAL UNIFICADA (1 m = 3,4 px):</text>')
    s.append('<text x="144" y="792" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">Proporção física 1 : 1 entre estágios</text>')
    sc_px = 3.4
    # 1) Claraboia 129,4 m -> barra de 440 px (x = 795..1235)
    s.append(f'<rect x="795" y="734" width="{v["diam_envelope_m"]*sc_px:.1f}" height="24" rx="12" fill="#56CFE1" fill-opacity="0.75" stroke="#8CE8F8" stroke-width="2"/>')
    s.append(f'<text x="1015" y="794" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#56CFE1">Claraboia: {v["diam_envelope_m"]:.1f} m</text>'.replace(".", ","))
    # 2) Mnemosine 22,0 m -> 74,8 px (x = 1280)
    s.append(f'<rect x="1310" y="738" width="{22.0*sc_px:.1f}" height="16" rx="8" fill="#90E0EF" stroke="#E0FBFC" stroke-width="1.8"/>')
    s.append('<text x="1347" y="794" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#90E0EF">22,0 m</text>')
    # 3) Nereida 21,4 m -> 72,8 px (x = 1520)
    s.append(f'<rect x="1535" y="738" width="{21.4*sc_px:.1f}" height="16" rx="6" fill="#FF9F1C" stroke="#FFD166" stroke-width="1.8"/>')
    s.append('<text x="1571" y="794" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#FF9F1C">21,4 m</text>')
    # 4) Prometeu+Ícaro 16,8 m -> 57,1 px (x = 1755)
    s.append(f'<rect x="1755" y="740" width="{16.8*sc_px:.1f}" height="12" rx="3" fill="#FFD166"/>')
    s.append('<text x="1784" y="794" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#FFD166">16,8 m</text>')
    # 5) Cofre Lázaro 1,68 m + Humano 1,75 m -> 6 px (x = 1995)
    s.append('<circle cx="2015" cy="746" r="5" fill="#52B788" stroke="#FFF3C4" stroke-width="1.5"/>')
    s.append('<text x="2015" y="794" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#74C69D">Lázaro 1,7 m</text>')

    # --- Cascata de Massa (y = 856..1220) ---
    s.append('<text x="120" y="864" font-family="Barlow Condensed" font-size="34" font-weight="700" letter-spacing="1.5" fill="#F4EFE6">CASCATA DE MASSA POR FASE (ESCALA √m PARA VISIBILIDADE DE 60,6 t A 0,38 t)</text>')

    cascade = [
        ("Partida Furna", v["m_launch_furna_kg"], "#FF7B47", "z = −11,2 km"),
        ("Emersão Mar Cego", v["m_aerostat_initial_kg"], "#56CFE1", "−41,8 t casco"),
        ("Estol + Geada CH₄", v["m_stall_kg"], "#F26444", "+1.180 kg gelo"),
        ("Teto Aeróstato", v["m_aerostat_ceiling_kg"], "#E8B954", "z = +228 km"),
        ("Ignição NTR", v["m_rocket_wet_kg"], "#FFD166", "I_sp = 940 s"),
        ("Ignição Ícaro", v["m_icaro_wet_kg"], "#FFF3C4", "I_sp = 465 s"),
        ("Entrada Lázaro", v["m_lazaro_total_kg"], "#74C69D", "z = +287 km"),
        ("Sementes Salvas", v["m_lazaro_core_kg"], "#52B788", "4.820 espécies"),
    ]
    bx = 120.0
    bw_each = 260.0
    max_sqrt = math.sqrt(v["m_launch_furna_kg"])
    for c_title, c_mass, c_col, c_sub in cascade:
        bh = max(18.0, 195.0 * math.sqrt(c_mass) / max_sqrt)
        by = 1122.0 - bh
        s.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw_each - 20:.1f}" height="{bh:.1f}" rx="4" fill="{c_col}" fill-opacity="0.84" stroke="{c_col}" stroke-width="2"/>')
        m_str = f"{int(round(c_mass)):,} kg".replace(",", ".")
        s.append(f'<text x="{bx + (bw_each-20)/2:.1f}" y="{by - 12:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="{c_col}">{m_str}</text>')
        s.append(f'<text x="{bx + (bw_each-20)/2:.1f}" y="1160" text-anchor="middle" font-family="Barlow Condensed" font-size="28" font-weight="600" fill="#F4EFE6">{c_title}</text>')
        s.append(f'<text x="{bx + (bw_each-20)/2:.1f}" y="1194" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">{c_sub}</text>')
        bx += bw_each

    # ========================================================================
    # MÓDULO B (x = 2265..3835, y = 32..1250)
    # ========================================================================
    s.append('<rect x="2265" y="32" width="1570" height="1218" rx="8" fill="#080E18" fill-opacity="0.95" stroke="#334155" stroke-width="1.6"/>')
    s.append('<text x="2300" y="84" font-family="Barlow Condensed" font-size="40" font-weight="700" letter-spacing="2" fill="#56CFE1">II · O APAGÃO DO Pu-238 &amp; A CORTINA INFRAVERMELHA</text>')
    s.append('<text x="2300" y="120" font-family="JetBrains Mono" font-size="26" fill="#B8C0CC">Por que o Anel Mnemosine chegou mudo (t_1/2 = 87,7 a) e por que Furna era cega abaixo de +182 km</text>')

    rx0, rx1, ry0, ry1 = 2425.0, 3775.0, 185.0, 565.0
    rpw, rph = rx1 - rx0, ry1 - ry0
    s.append(f'<rect x="{rx0}" y="{ry0}" width="{rpw}" height="{rph}" fill="#0B1524" stroke="#1E293B" stroke-width="1.4"/>')

    y_min_bus = ry1 - (65.0 / 520.0) * rph
    s.append(f'<rect x="{rx0}" y="{y_min_bus:.1f}" width="{rpw}" height="{ry1 - y_min_bus:.1f}" fill="#F26444" fill-opacity="0.16"/>')
    s.append(f'<line x1="{rx0}" y1="{y_min_bus:.1f}" x2="{rx1}" y2="{y_min_bus:.1f}" stroke="#F26444" stroke-width="2.4" stroke-dasharray="8,6"/>')
    s.append(f'<text x="{rx0 + 20}" y="{y_min_bus - 12:.1f}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#F26444">Limiar aviônico: 65,0 W_e</text>')

    for w_tick in [0, 100, 200, 300, 400, 500]:
        yw = ry1 - (w_tick / 520.0) * rph
        s.append(f'<line x1="{rx0}" y1="{yw:.1f}" x2="{rx1}" y2="{yw:.1f}" stroke="#162438" stroke-width="1"/>')
        s.append(f'<text x="{rx0 - 14}" y="{yw + 9:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="26" fill="#CBD5E1">{w_tick}</text>')
    s.append('<text x="2312" y="385" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#CBD5E1" transform="rotate(-90 2312 385)">Potência Elétrica [W_e]</text>')

    for yr_tick in [0, 50, 100, 150, 197.9, 247]:
        xyr = rx0 + (yr_tick / 260.0) * rpw
        col_t = "#F26444" if yr_tick == 197.9 else ("#FFD166" if yr_tick == 247 else "#CBD5E1")
        lbl_t = "197,9" if yr_tick == 197.9 else str(int(yr_tick))
        s.append(f'<line x1="{xyr:.1f}" y1="{ry0}" x2="{xyr:.1f}" y2="{ry1}" stroke="{col_t}" stroke-width="{2.0 if yr_tick in (197.9, 247) else 1.0}" stroke-opacity="{0.55 if yr_tick in (197.9, 247) else 0.2}"/>')
        s.append(f'<text x="{xyr:.1f}" y="{ry1 + 34:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="{col_t}">{lbl_t}</text>')
    s.append(f'<text x="{(rx0+rx1)/2:.1f}" y="{ry1 + 72:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">Tempo Orbital Secular desde o Naufrágio da Berenice [anos]</text>')

    rtg_pts = [f"{rx0 + (row['year'] / 260.0) * rpw:.1f},{ry1 - (row['p_el_w'] / 520.0) * rph:.1f}" for row in rtg["curve"]]
    s.append(f'<polyline points="{" ".join(rtg_pts)}" fill="none" stroke="#56CFE1" stroke-width="4.8"/>')

    x_blk = rx0 + (197.9 / 260.0) * rpw
    s.append(f'<circle cx="{x_blk:.1f}" cy="{y_min_bus:.1f}" r="9" fill="#F26444" stroke="#FFF3C4" stroke-width="2.5"/>')
    s.append(f'<line x1="{x_blk:.1f}" y1="{y_min_bus - 12:.1f}" x2="{x_blk - 45:.1f}" y2="275" stroke="#F26444" stroke-width="2"/>')
    s.append(f'<text x="{x_blk - 55:.1f}" y="268" text-anchor="end" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FF8566">Ano 197,9: Apagão do rádio</text>')

    x_247 = rx0 + (247.0 / 260.0) * rpw
    y_247 = ry1 - (39.6 / 520.0) * rph
    s.append(f'<circle cx="{x_247:.1f}" cy="{y_247:.1f}" r="9" fill="#FFD166" stroke="#070C15" stroke-width="2.5"/>')
    s.append(f'<line x1="{x_247:.1f}" y1="{y_247 - 12:.1f}" x2="{x_247 - 20:.1f}" y2="365" stroke="#FFD166" stroke-width="2"/>')
    s.append(f'<text x="{x_247 - 28:.1f}" y="356" text-anchor="end" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFD166">Ano 247: 39,6 W_e (mudo)</text>')

    sx0, sx1, sy0, sy1 = 2425.0, 3775.0, 735.0, 1135.0
    spw, sph = sx1 - sx0, sy1 - sy0
    s.append('<text x="2425" y="714" font-family="Barlow Condensed" font-size="32" font-weight="700" fill="#90E0EF">TRANSMISSÃO ÓPTICA VERTICAL exp(−τ) DO MAR CEGO AO ESPAÇO</text>')
    s.append(f'<rect x="{sx0}" y="{sy0}" width="{spw}" height="{sph}" fill="#0B1524" stroke="#1E293B" stroke-width="1.4"/>')

    for z_tk in [0, 50, 100, 142, 182, 228, 260]:
        xz = sx0 + (z_tk / 260.0) * spw
        col_z = "#8CE8F8" if z_tk == 182 else ("#FFD166" if z_tk == 228 else "#CBD5E1")
        s.append(f'<line x1="{xz:.1f}" y1="{sy0}" x2="{xz:.1f}" y2="{sy1}" stroke="{col_z}" stroke-width="{2.0 if z_tk in (182, 228) else 1.0}" stroke-opacity="{0.60 if z_tk in (182, 228) else 0.2}"/>')
        s.append(f'<text x="{xz:.1f}" y="{sy1 + 34:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="{col_z}">+{z_tk}</text>')
    s.append(f'<text x="{(sx0+sx1)/2:.1f}" y="{sy1 + 74:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">Altitude Atmosférica z [km] (transmissão de 0% a 100%)</text>')

    for tr_pct in [0, 50, 100]:
        ytr = sy1 - (tr_pct / 100.0) * sph
        s.append(f'<text x="{sx0 - 14}" y="{ytr + 9:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="26" fill="#CBD5E1">{tr_pct}%</text>')

    cia_pts, lid_pts = [], []
    for row in model["atm_sampled"]:
        zk = row["z_km"]
        if zk > 260:
            continue
        xz = sx0 + (zk / 260.0) * spw
        tr_ir = math.exp(-row["tau_ir"])
        tau_vis = row["tau_ir"] * 0.42 + (8.0 if zk < 162 else 0.0) * math.exp(-max(0.0, zk - 140) / 10.0)
        tr_lid = math.exp(-tau_vis)
        cia_pts.append(f"{xz:.1f},{sy1 - tr_ir * sph:.1f}")
        lid_pts.append(f"{xz:.1f},{sy1 - tr_lid * sph:.1f}")

    s.append(f'<polyline points="{" ".join(cia_pts)}" fill="none" stroke="#FF8566" stroke-width="4.2"/>')
    s.append(f'<polyline points="{" ".join(lid_pts)}" fill="none" stroke="#74C69D" stroke-width="4.5" stroke-dasharray="10,6"/>')
    s.append(f'<text x="{sx0 + 28}" y="{sy0 + 54}" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#FF8566">— IV Térmico H₂–H₂ CIA (58 µm)</text>')
    s.append(f'<text x="{sx0 + 28}" y="{sy0 + 94}" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#74C69D">-- Lidar 1,06 µm &amp; Visível (99,9% em +228 km)</text>')

    # ========================================================================
    # MÓDULO C (x = 3865..5410, y = 32..1250)
    # ========================================================================
    s.append('<rect x="3865" y="32" width="1545" height="1218" rx="8" fill="#080E18" fill-opacity="0.95" stroke="#334155" stroke-width="1.6"/>')
    s.append('<text x="3900" y="84" font-family="Barlow Condensed" font-size="40" font-weight="700" letter-spacing="2" fill="#FFD166">III · AEROCAPTURA EM H₂ &amp; EQUAÇÕES DE PROJETO</text>')
    s.append('<text x="3900" y="120" font-family="JetBrains Mono" font-size="26" fill="#B8C0CC">Pulso térmico e desaceleração do Cofre Lázaro (L/D = 0,32) + leis físicas verificadas</text>')

    cx0, cx1, cy0, cy1 = 4015.0, 5345.0, 185.0, 565.0
    cpw, cph = cx1 - cx0, cy1 - cy0
    s.append(f'<rect x="{cx0}" y="{cy0}" width="{cpw}" height="{cph}" fill="#0B1524" stroke="#1E293B" stroke-width="1.4"/>')

    v_curve, g_curve, q_curve = [], [], []
    for i in range(81):
        ts = i * 5.0
        xx = cx0 + (ts / 400.0) * cpw
        v_kms = 0.35 + 14.72 / (1.0 + math.exp((ts - 118.0) / 34.0))
        g_val = orb["decel_peak_g"] * math.exp(-((ts - 116.0) / 42.0) ** 2) + 1.15 * math.exp(-((ts - 255.0) / 55.0) ** 2)
        q_val = orb["q_heat_mw_m2"] * math.exp(-((ts - 96.0) / 33.0) ** 2)
        v_curve.append(f"{xx:.1f},{cy1 - (v_kms / 16.5) * cph:.1f}")
        g_curve.append(f"{xx:.1f},{cy1 - (g_val / 12.0) * cph:.1f}")
        q_curve.append(f"{xx:.1f},{cy1 - (q_val / 12.0) * cph:.1f}")

    for y_idx, lbl_g in [(0, "0"), (4, "4"), (8, "8"), (12, "12")]:
        yg = cy1 - (y_idx / 12.0) * cph
        s.append(f'<line x1="{cx0}" y1="{yg:.1f}" x2="{cx1}" y2="{yg:.1f}" stroke="#162438" stroke-width="1"/>')
        s.append(f'<text x="{cx0 - 14}" y="{yg + 9:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="26" fill="#FF8566">{lbl_g}</text>')

    for t_tk in [0, 100, 200, 300, 400]:
        xtk = cx0 + (t_tk / 400.0) * cpw
        s.append(f'<text x="{xtk:.1f}" y="{cy1 + 34:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#CBD5E1">{t_tk} s</text>')
    s.append(f'<text x="{(cx0+cx1)/2:.1f}" y="{cy1 + 70:.1f}" text-anchor="middle" font-family="JetBrains Mono" font-size="26" fill="#94A3B8">Tempo desde a Interface de Aerocaptura z = +287 km [s]</text>')

    s.append(f'<polyline points="{" ".join(v_curve)}" fill="none" stroke="#90E0EF" stroke-width="4.2"/>')
    s.append(f'<polyline points="{" ".join(q_curve)}" fill="none" stroke="#FFD166" stroke-width="4.2"/>')
    s.append(f'<polyline points="{" ".join(g_curve)}" fill="none" stroke="#FF5E3A" stroke-width="4.5" stroke-dasharray="10,5"/>')

    s.append(f'<text x="{cx0 + 520}" y="{cy0 + 48}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FFD166">Pico térmico: {orb["q_heat_mw_m2"]:.1f} MW/m² (+{orb["z_peak_heat_km"]} km)</text>'.replace(".", ","))
    s.append(f'<text x="{cx0 + 520}" y="{cy0 + 86}" font-family="JetBrains Mono" font-size="26" font-weight="700" fill="#FF5E3A">Desaceleração máx.: {orb["decel_peak_g"]:.1f} g (&lt; 15 g limite bio)</text>'.replace(".", ","))
    s.append(f'<text x="{cx0 + 520}" y="{cy0 + 124}" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="#90E0EF">Velocidade v(t): 15,07 → 0,35 km/s</text>')

    s.append('<rect x="3900" y="665" width="1475" height="555" rx="6" fill="#0B1524" stroke="#C9A86A" stroke-width="1.4" stroke-opacity="0.6"/>')
    s.append('<text x="3930" y="712" font-family="Barlow Condensed" font-size="34" font-weight="700" letter-spacing="1.5" fill="#E8B954">SISTEMA FECHADO DE EQUAÇÕES FÍSICAS DA MISSÃO</text>')

    eq_rows = [
        ("1. Esfera de Hill Galáctica:", "R_H = R_gal · (M_p / 3 M_gal)^(1/3) = 5.033 UA  ≫  r_a = 1,542 UA", "#56CFE1"),
        ("2. Atmosfera Cinza Eddington:", "T⁴(τ) = ¾ (F_int / σ) (τ + ⅔)  ⇒  T(⅔) = 49,48 K · T_pele = 41,61 K", "#8CE8F8"),
        ("3. Empuxo em Hidrogênio:", "Δρ = (P / R) · [M_atm / (Z T_amb) − M_H2 / T_int] = 0,0152 kg/m³ (+228 km)", "#FFD166"),
        ("4. Tsiolkovsky Bimotores (g_⊕):", "Δv = g_⊕ [940 ln(11.862/4.219) + 465 ln(1.539/374)] = 15.979 m/s", "#F4EFE6"),
        ("5. Deórbita Inbound (−18,4 min):", "Δv_⊥ = (r_aero / r_int) v_p,novo − v_⊥,i = −113,1 m/s  ⇒  h_p → +287 km", "#FF8566"),
        ("6. Fotometria Solar (19,4 al):", "m_V = M_V,☉ + 5 log₁₀(5,948 pc / 10 pc) = 4,83 − 1,13 = +3,70 mag", "#74C69D"),
    ]
    ey = 768
    for eq_lbl, eq_math, eq_col in eq_rows:
        s.append(f'<text x="3930" y="{ey}" font-family="Barlow Condensed" font-size="29" font-weight="700" fill="#CBD5E1">{eq_lbl}</text>')
        s.append(f'<text x="3930" y="{ey + 36}" font-family="JetBrains Mono" font-size="26" font-weight="600" fill="{eq_col}">{eq_math}</text>')
        ey += 76

    s.append("</svg>")
    return "\n".join(s)
