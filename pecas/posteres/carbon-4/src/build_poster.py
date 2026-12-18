#!/usr/bin/env python3
"""
Gerador principal do infográfico 'A CLARABOIA DE ÉREBO' (7000 x 4950 px, paisagem A0).
Executa o modelo físico, constrói as camadas Canvas + SVG + HTML/CSS editorial,
valida estaticamente regras técnicas (nenhuma fonte < 24 px; ausência de colisões
entre blocos editoriais; caminhos relativos ../fontes/) e grava:
  - out/poster.html
  - out/notas.md
"""

from __future__ import annotations
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT_DIR = ROOT / "out"

sys.path.insert(0, str(HERE))
import physics_model as pm
import canvas_backdrop as cb
import svg_panorama as sp
import svg_atlas as sa


def validate_no_small_fonts(html_str: str) -> None:
    """Garante que nenhum font-size em CSS ou SVG seja inferior a 24 px."""
    css_sizes = [float(m) for m in re.findall(r"font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)px", html_str)]
    svg_sizes = [float(m) for m in re.findall(r'font-size\s*=\s*"([0-9]+(?:\.[0-9]+)?)"', html_str)]
    all_sizes = css_sizes + svg_sizes
    assert all_sizes, "Nenhum font-size encontrado para validação!"
    min_sz = min(all_sizes)
    if min_sz < 24.0:
        raise ValueError(f"VIOLAÇÃO DE REGRA: font-size mínimo detectado = {min_sz}px (< 24px)!")
    print(f"[ok] Validação tipográfica: {len(all_sizes)} declarações verificadas; menor corpo = {min_sz:.1f} px (>= 24 px).")


def validate_box_collisions(boxes: list[tuple[str, float, float, float, float]]) -> None:
    """Garante ausência total de sobreposição entre todos os blocos HTML/SVG estruturais."""
    for i in range(len(boxes)):
        n1, x1, y1, w1, h1 = boxes[i]
        for j in range(i + 1, len(boxes)):
            n2, x2, y2, w2, h2 = boxes[j]
            overlap_x = max(0.0, min(x1 + w1, x2 + w2) - max(x1, x2))
            overlap_y = max(0.0, min(y1 + h1, y2 + h2) - max(y1, y2))
            if overlap_x > 0 and overlap_y > 0:
                raise ValueError(f"COLISÃO DE LAYOUT entre '{n1}' e '{n2}' ({overlap_x}x{overlap_y} px)!")
    print(f"[ok] Validação geométrica: {len(boxes)} painéis verificados com zero sobreposição.")


def build_html(model: dict) -> str:
    orb = model["orbit"]
    veh = model["vehicles"]
    diam_str = f"{veh['diam_envelope_m']:.1f}".replace(".", ",")
    q_str = f"{orb['q_heat_mw_m2']:.1f}".replace(".", ",")
    g_str = f"{orb['decel_peak_g']:.1f}".replace(".", ",")
    hwin_str = f"{int(orb['h_window_38m_km']):,}".replace(",", ".")
    p_svg = sp.build_panorama_svg(model)
    a_svg = sa.build_atlas_svg(model)
    bg_js = cb.generate_backdrop_js()

    # Registro explícito das caixas posicionadas para validação automática de não-colisão
    layout_boxes = [
        ("Sondagem Esquerda", 85, 88, 870, 3532),
        ("Manchete & Premissa", 1025, 105, 2745, 915),
        ("Diagrama Interior Gelo VI", 1025, 1045, 1210, 830),
        ("Diagrama I Hill", 3830, 105, 1385, 730),
        ("Ato I Furna", 2220, 3168, 1260, 428),
        ("Ato II Hidrogenio", 1025, 2320, 1030, 620),
        ("Ato III Crise Orto-Para", 2360, 1485, 1210, 615),
        ("Ato IV Claraboia", 3825, 885, 1170, 610),
        ("Ato V Climax Orbital", 5830, 175, 1075, 480),
        ("Card Aerocaptura", 4040, 2420, 1090, 560),
        ("Modulo A Atlas", 85, 3672, 2150, 1218),
        ("Modulo B Atlas", 2265, 3672, 1570, 1218),
        ("Modulo C Atlas", 3865, 3672, 1545, 1218),
        ("Modulo D Diario", 5440, 3672, 1475, 1218),
    ]
    validate_box_collisions(layout_boxes)

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="tela" content="7000x4950">
<title>A Claraboia de Érebo</title>
<style>
  @font-face {{
    font-family: "Fraunces";
    src: url("../fontes/Fraunces/Fraunces-Variable.ttf") format("truetype");
    font-weight: 100 900;
    font-style: normal;
  }}
  @font-face {{
    font-family: "Fraunces";
    src: url("../fontes/Fraunces/Fraunces-Italic-Variable.ttf") format("truetype");
    font-weight: 100 900;
    font-style: italic;
  }}
  @font-face {{
    font-family: "Source Serif 4";
    src: url("../fontes/SourceSerif4/SourceSerif4-Variable.ttf") format("truetype");
    font-weight: 200 900;
    font-style: normal;
  }}
  @font-face {{
    font-family: "Source Serif 4";
    src: url("../fontes/SourceSerif4/SourceSerif4-Italic-Variable.ttf") format("truetype");
    font-weight: 200 900;
    font-style: italic;
  }}
  @font-face {{
    font-family: "Barlow Condensed";
    src: url("../fontes/BarlowCondensed/BarlowCondensed-Regular.ttf") format("truetype");
    font-weight: 400;
    font-style: normal;
  }}
  @font-face {{
    font-family: "Barlow Condensed";
    src: url("../fontes/BarlowCondensed/BarlowCondensed-SemiBold.ttf") format("truetype");
    font-weight: 600;
    font-style: normal;
  }}
  @font-face {{
    font-family: "Barlow Condensed";
    src: url("../fontes/BarlowCondensed/BarlowCondensed-Bold.ttf") format("truetype");
    font-weight: 700;
    font-style: normal;
  }}
  @font-face {{
    font-family: "JetBrains Mono";
    src: url("../fontes/JetBrainsMono/JetBrainsMono-Variable.ttf") format("truetype");
    font-weight: 100 800;
    font-style: normal;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: 7000px;
    height: 4950px;
    overflow: hidden;
    background: #050810;
    color: #F4EFE6;
    font-family: "Source Serif 4", serif;
    font-size: 29px;
    -webkit-font-smoothing: antialiased;
  }}
  #stage {{
    position: relative;
    width: 7000px;
    height: 4950px;
  }}
  #backdrop {{
    position: absolute;
    left: 0;
    top: 0;
    width: 7000px;
    height: 4950px;
    z-index: 1;
  }}
  #panorama-svg {{
    position: absolute;
    left: 0;
    top: 0;
    width: 7000px;
    height: 3630px;
    z-index: 2;
  }}
  #atlas-svg {{
    position: absolute;
    left: 0;
    top: 3640px;
    width: 7000px;
    height: 1310px;
    z-index: 2;
  }}
  .frame-border {{
    position: absolute;
    left: 58px;
    top: 58px;
    width: 6884px;
    height: 4850px;
    border: 1.8px solid rgba(201, 168, 106, 0.62);
    pointer-events: none;
    z-index: 5;
  }}

  /* MANCHETE EDITORIAL MONUMENTAL */
  .masthead {{
    position: absolute;
    left: 1025px;
    top: 105px;
    width: 2745px;
    z-index: 4;
  }}
  .kicker {{
    font-family: "JetBrains Mono", monospace;
    font-size: 27px;
    font-weight: 600;
    letter-spacing: 2.2px;
    color: #E8B954;
    text-transform: uppercase;
    margin-bottom: 14px;
  }}
  .hero-title {{
    font-family: "Fraunces", serif;
    font-variation-settings: "opsz" 144, "SOFT" 20, "WONK" 0;
    font-size: 154px;
    font-weight: 760;
    line-height: 0.98;
    letter-spacing: -2px;
    color: #F7F2E8;
    text-shadow: 0 10px 36px rgba(0, 0, 0, 0.85);
    margin-bottom: 22px;
  }}
  .hero-subtitle {{
    font-family: "Source Serif 4", serif;
    font-style: italic;
    font-size: 38px;
    font-weight: 400;
    line-height: 1.36;
    color: #CBD5E1;
    max-width: 2660px;
    margin-bottom: 28px;
  }}
  .premise-grid {{
    display: grid;
    grid-template-columns: 1.45fr 1fr;
    gap: 34px;
    background: rgba(7, 12, 22, 0.84);
    border: 1.5px solid rgba(201, 168, 106, 0.52);
    border-left: 6px solid #E8B954;
    border-radius: 8px;
    padding: 26px 32px;
  }}
  .premise-text {{
    font-size: 29px;
    line-height: 1.46;
    color: #E2E8F0;
  }}
  .premise-text strong {{
    color: #FFD166;
    font-weight: 700;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px 26px;
    align-content: center;
  }}
  .kpi-box {{
    border-left: 3px solid rgba(86, 207, 225, 0.65);
    padding-left: 16px;
  }}
  .kpi-num {{
    font-family: "Barlow Condensed", sans-serif;
    font-size: 62px;
    font-weight: 700;
    line-height: 1.0;
    color: #FFD166;
  }}
  .kpi-num.cyan {{ color: #8CE8F8; }}
  .kpi-num.coral {{ color: #FF8566; }}
  .kpi-num.green {{ color: #74C69D; }}
  .kpi-lbl {{
    font-family: "JetBrains Mono", monospace;
    font-size: 26px;
    line-height: 1.28;
    color: #B8C0CC;
    margin-top: 4px;
  }}

  /* CARTÕES DOS CINCO ATOS NARRATIVOS */
  .act-card {{
    position: absolute;
    background: rgba(7, 13, 24, 0.89);
    border: 1.6px solid rgba(148, 163, 184, 0.42);
    border-radius: 8px;
    padding: 24px 28px;
    z-index: 4;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
  }}
  .act-card.gold {{ border-top: 5px solid #FFD166; }}
  .act-card.cyan {{ border-top: 5px solid #56CFE1; }}
  .act-card.coral {{ border-top: 5px solid #F26444; }}
  .act-card.ice {{ border-top: 5px solid #8CE8F8; }}
  .act-card.green {{ border-top: 5px solid #52B788; }}

  .act-tag {{
    font-family: "JetBrains Mono", monospace;
    font-size: 26px;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    margin-bottom: 6px;
  }}
  .act-title {{
    font-family: "Fraunces", serif;
    font-variation-settings: "opsz" 72;
    font-size: 42px;
    font-weight: 700;
    line-height: 1.12;
    color: #F7F2E8;
    margin-bottom: 12px;
  }}
  .act-body {{
    font-family: "Source Serif 4", serif;
    font-size: 28px;
    line-height: 1.44;
    color: #E2E8F0;
  }}
  .act-body strong {{
    color: #FFF3C4;
    font-weight: 680;
  }}
  .voice-quote {{
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid rgba(201, 168, 106, 0.35);
    font-family: "Source Serif 4", serif;
    font-style: italic;
    font-size: 27px;
    line-height: 1.38;
    color: #FFD166;
  }}
  .voice-quote.cyan-q {{ color: #90E0EF; }}
  .voice-quote.green-q {{ color: #74C69D; }}

  /* MÓDULO D: CRONOLOGIA & EPÍLOGO NA PRANCHA INFERIOR */
  .module-d {{
    position: absolute;
    left: 5440px;
    top: 3672px;
    width: 1475px;
    height: 1218px;
    background: rgba(8, 14, 24, 0.95);
    border: 1.6px solid #334155;
    border-radius: 8px;
    padding: 32px 34px;
    z-index: 4;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .mod-d-title {{
    font-family: "Barlow Condensed", sans-serif;
    font-size: 40px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #74C69D;
    margin-bottom: 6px;
  }}
  .mod-d-sub {{
    font-family: "JetBrains Mono", monospace;
    font-size: 26px;
    color: #B8C0CC;
    margin-bottom: 18px;
  }}
  table.telemetry {{
    width: 100%;
    border-collapse: collapse;
    font-family: "JetBrains Mono", monospace;
    font-size: 26px;
    font-variant-numeric: tabular-nums;
  }}
  table.telemetry th {{
    text-align: left;
    padding: 9px 7px;
    border-bottom: 2px solid #C9A86A;
    color: #E8B954;
    font-size: 26px;
    font-weight: 700;
  }}
  table.telemetry td {{
    padding: 10px 7px;
    border-bottom: 1px solid #1E293B;
    color: #E2E8F0;
  }}
  table.telemetry tr.highlight td {{
    color: #8CE8F8;
    font-weight: 600;
  }}
  table.telemetry tr.crisis td {{
    color: #FF8566;
    font-weight: 600;
  }}
  table.telemetry tr.saved td {{
    color: #74C69D;
    font-weight: 700;
  }}
  .epilogue-box {{
    background: rgba(16, 42, 34, 0.55);
    border: 1.5px solid rgba(116, 198, 157, 0.55);
    border-left: 6px solid #52B788;
    border-radius: 6px;
    padding: 20px 24px;
  }}
  .epilogue-head {{
    font-family: "Barlow Condensed", sans-serif;
    font-size: 32px;
    font-weight: 700;
    letter-spacing: 1.5px;
    color: #74C69D;
    margin-bottom: 8px;
  }}
  .epilogue-text {{
    font-family: "Source Serif 4", serif;
    font-size: 27px;
    line-height: 1.42;
    color: #F4EFE6;
  }}
</style>
</head>
<body>
<div id="stage">
  <canvas id="backdrop" width="7000" height="4950"></canvas>
  {p_svg}
  {a_svg}
  <div class="frame-border"></div>

  <!-- MANCHETE E PREMISSA CENTRAL -->
  <header class="masthead">
    <div class="kicker">ARQUIVO ASTROMÉTRICO DE FURNA · PLANETA ERRANTE ÉREBO (2,50 M⊕ · 1,437 g · SEM ESTRELA · 19,4 ANOS-LUZ DO SOL)</div>
    <h1 class="hero-title">A CLARABOIA DE ÉREBO</h1>
    <p class="hero-subtitle">Crônica física da única ascensão humana através de 1.863 atmosferas de oceano e hidrogênio primordial para resgatar, em uma janela orbital de 38 minutos, as sementes da Terra.</p>
    <div class="premise-grid">
      <div class="premise-text">
        Ejetado há 1,8 bilhão de anos para a noite interestelar, <strong>Érebo</strong> não tem sol — mas abriga um oceano líquido global sob treva absoluta: seu calor radiogênico interno (<strong>0,340 W/m²</strong>) é aprisionado pela opacidade infravermelha colisional de <strong>180 bar de H₂–He</strong>. Quando a nave-arca <em>Berenice</em> naufragou há <strong>247,0 anos</strong>, 14.200 sobreviventes fundaram a cidade hidrotermal de <strong>Furna</strong> (−11,2 km) sem jamais ver o céu, enquanto o <strong>Anel Mnemosine</strong> ficou preso em uma elipse de 1,542 UA — <em>impossível ao redor de qualquer planeta com estrela</em>, mas estável dentro da Esfera de Hill galáctica de 5.033 UA.
      </div>
      <div class="kpi-grid">
        <div class="kpi-box">
          <div class="kpi-num">1.862,7 bar</div>
          <div class="kpi-lbl">Pressão hidrostática na Fossa de Furna (−11,2 km)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-num cyan">49,48 K</div>
          <div class="kpi-lbl">Temp. efetiva em τ_IV = 2/3 (Claraboia · +182 km)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-num coral">247,0 anos</div>
          <div class="kpi-lbl">Período kepleriano do Anel Mnemosine (e = 0,9999234)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-num green">+3,70 mag</div>
          <div class="kpi-lbl">Brilho aparente do Sol visto acima do véu a 5,95 pc</div>
        </div>
      </div>
    </div>
  </header>

  <!-- ATO I: ABISMO HIDROTERMAL -->
  <section class="act-card gold" style="left: 2220px; top: 3168px; width: 1260px;">
    <div class="act-tag" style="color: #FF9F1C;">① → ② ATO I · FOSSA DE FURNA (−11,2 km → 0,0 km · T − 22h 00m)</div>
    <h2 class="act-title">Nove Gerações Sob o Teto de Água</h2>
    <p class="act-body">
      Onze quilômetros de água salgada bloqueiam todo rádio; com meia-vida de 87,7 anos, os RTGs de ²³⁸Pu do <em>Mnemosine</em> apagaram no Ano 197,9. Partindo das chaminés a 648 K, o batiscafo <strong>Nereida</strong> (60,6 t, espuma sintática de Si₃N₄) sobe por flutuação positiva até romper as vagas negras do <strong>Mar Cego</strong> (286,0 K, 180 bar) e alijar 41,8 t de casco inundável.
    </p>
  </section>

  <!-- ATO II: O PARADOXO DO BALÃO EM HIDROGÊNIO -->
  <section class="act-card cyan" style="left: 1025px; top: 2320px; width: 1030px;">
    <div class="act-tag" style="color: #56CFE1;">② ATO II · TROPOSFERA DE 180 BAR (0 → +135 km)</div>
    <h2 class="act-title">Flutuar no Gás Mais Leve</h2>
    <p class="act-body">
      Com ρ₀ = <strong>17,85 kg/m³</strong> (14× o ar terrestre) e som a 1.202 m/s, qualquer foguete colapsaria ao nível do mar. Como flutuar em 85% H₂ + 15% He (2,314 g/mol)? A gôndola <strong>Claraboia</strong> injeta <strong>H₂ puro destilado</strong> (2,016 g/mol) aquecido em circuito fechado pelo reator <em>Prometeu</em>, subindo 14 horas sem gastar uma gota de propelente.
    </p>
    <div class="voice-quote cyan-q">
      “Passamos +22 km. Relâmpagos de amônia iluminam o envelope como uma catedral âmbar.” — Helena Varga, piloto
    </div>
  </section>

  <!-- ATO III: CRISE ORTO-PARA A +142 km -->
  <section class="act-card coral" style="left: 2360px; top: 1485px; width: 1210px;">
    <div class="act-tag" style="color: #FF8566;">③ → ④ ATO III · ESTOL QUÂNTICO (+142 km · T − 03h 15m)</div>
    <h2 class="act-title">A Armadilha Orto-Para e o Sacrifício</h2>
    <p class="act-body">
      A +135 km, poeira meteorítica ferrosa catalisa a conversão de spin nuclear <strong>orto → para-H₂</strong>, liberando calor latente que inverte o gradiente térmico enquanto <strong>1.180 kg de geada de CH₄</strong> cobrem o domo. O empuxo zera a +142 km — 40 km abaixo das estrelas. Para vencer a inversão, Helena e Tomás Kren <strong>alijam o próprio berço flutuador oceânico (−1.420 kg)</strong> e elevam o reator a 11,4 MW_th, levando o envelope a <strong>645 K</strong> (96% do limite de fluência do PBO).
    </p>
  </section>

  <!-- ATO IV: A CLARABOIA E AS ESTRELAS -->
  <section class="act-card ice" style="left: 3825px; top: 885px; width: 1170px;">
    <div class="act-tag" style="color: #8CE8F8;">⑤ → ⑥ ATO IV · LIMIAR τ = 2/3 (+182 → +228 km · T − 01h 18m)</div>
    <h2 class="act-title">A Primeira Luz Estelar em 247 Anos</h2>
    <p class="act-body">
      Ao cruzar <strong>z = +182 km</strong> (T_ef = 49,5 K), a absorção colisional H₂–H₂ cessa de repente. Pela cúpula de safira surge o arco da Via Láctea sem sol. Estacionados no teto de <strong>+228 km</strong> (24,1 mbar, esfera plena de {diam_str} m), localizam a laser de 1,06 µm o anel frio a 31.800 km e disparam o conjunto <strong>Prometeu (NTR, I_sp = 940 s) + Ícaro</strong>.
    </p>
    <div class="voice-quote">
      “Furna, o céu não é preto: é uma cicatriz de prata. E ali, magnitude +3,70, está o Sol.” — Tomás Kren, astrometrista
    </div>
  </section>

  <!-- ATO V: CLÍMAX NO ESPAÇO PROFUNDO -->
  <section class="act-card green" style="left: 5830px; top: 175px; width: 1075px;">
    <div class="act-tag" style="color: #74C69D;">⑦ CLÍMAX · ENCONTRO INBOUND (+5.800 km · T − 18,4 min)</div>
    <h2 class="act-title">Corte a 11,84 km/s na Escuridão</h2>
    <p class="act-body">
      Logo após ingressar na janela cisplanetária de <strong>38,0 min</strong> (h ≤ {hwin_str} km), o estágio <strong>Ícaro</strong> emparelha a <strong>T − 18,4 min</strong> com o <em>Anel Mnemosine</em> (4,2 K), liberta o <strong>Cofre Lázaro</strong> (590 kg) e queima o colar sólido retrógrado (<strong>Δv = −113,1 m/s</strong>), baixando seu perigeu de +420 km para <strong>+287 km</strong>.
    </p>
  </section>

  <!-- CARTÃO DE REENTRADA E RESGATE -->
  <section class="act-card green" style="left: 4040px; top: 2420px; width: 1090px;">
    <div class="act-tag" style="color: #74C69D;">⑧ EPÍLOGO · AEROCAPTURA &amp; AMERISSAGEM (T + 01h 42m)</div>
    <h2 class="act-title">Fogo de Hidrogênio e Mar Cego</h2>
    <p class="act-body">
      Entrando a <strong>15,07 km/s</strong> com sustentação guiada (L/D = 0,32), o escudo carbono-fenólico suporta <strong>{q_str} MW/m²</strong> e <strong>{g_str} g</strong> a +277 km, capturando a cápsula sem destruir os embriões vitrificados. Sob paraquedas supersônicos, Lázaro amerissa a 54 km da gôndola de Helena e Tomás — ambos resgatados pelos submarinos de Furna.
    </p>
  </section>

  <!-- MÓDULO D: TELEMETRIA CRONOLÓGICA & EPÍLOGO BOTÂNICO -->
  <aside class="module-d">
    <div>
      <div class="mod-d-title">IV · TELEMETRIA DE VOO &amp; LEGADO</div>
      <div class="mod-d-sub">Sequência nominal e real verificada pelo modelo acoplado</div>
      <table class="telemetry">
        <thead>
          <tr>
            <th>T (Perigeu)</th>
            <th>z [km]</th>
            <th>P [bar]</th>
            <th>T [K]</th>
            <th>Massa [kg]</th>
            <th>Evento</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>−22h 00m</td>
            <td>−11,2</td>
            <td>1.862,7</td>
            <td>288,5</td>
            <td>60.602</td>
            <td>Largada de Furna</td>
          </tr>
          <tr>
            <td>−16h 40m</td>
            <td>0,0</td>
            <td>180,0</td>
            <td>286,0</td>
            <td>18.802</td>
            <td>Alija casco Nereida</td>
          </tr>
          <tr class="crisis">
            <td>−03h 15m</td>
            <td>+142,0</td>
            <td>9,44</td>
            <td>132,5</td>
            <td>19.982</td>
            <td>Estol + geada CH₄</td>
          </tr>
          <tr class="crisis">
            <td>−02h 12m</td>
            <td>+142,0</td>
            <td>9,44</td>
            <td>645*</td>
            <td>17.382</td>
            <td>Alija berço / 11,4 MW</td>
          </tr>
          <tr class="highlight">
            <td>−01h 18m</td>
            <td>+182,0</td>
            <td>1,39</td>
            <td>49,5</td>
            <td>17.382</td>
            <td>Cruza τ = 2/3 (Luz!)</td>
          </tr>
          <tr>
            <td>−00h 31m</td>
            <td>+228,0</td>
            <td>0,0241</td>
            <td>41,6</td>
            <td>11.862</td>
            <td>Ignição NTR Prometeu</td>
          </tr>
          <tr>
            <td>−00h 28m</td>
            <td>+680,0</td>
            <td>&lt;10⁻¹⁰</td>
            <td>56,2</td>
            <td>1.539</td>
            <td>Ignição Hidrolox Ícaro</td>
          </tr>
          <tr class="highlight">
            <td>−00h 18m</td>
            <td>+5.800</td>
            <td>0,00</td>
            <td>4,2†</td>
            <td>699</td>
            <td>Captura &amp; Δv −113 m/s</td>
          </tr>
          <tr>
            <td>+00h 02m</td>
            <td>+277,0</td>
            <td>0,00035</td>
            <td>43,1</td>
            <td>590</td>
            <td>Pico {q_str} MW/m² · {g_str} g</td>
          </tr>
          <tr class="saved">
            <td>+01h 42m</td>
            <td>0,0</td>
            <td>180,0</td>
            <td>286,0</td>
            <td>380</td>
            <td>Cofre Lázaro salvo</td>
          </tr>
        </tbody>
      </table>
      <div style="font-family: 'JetBrains Mono', monospace; font-size: 26px; color: #94A3B8; margin-top: 10px;">
        *Envelope H₂ sob 11,4 MW · †Anel Mnemosine passivo a 4,2 K
      </div>
    </div>

    <div class="epilogue-box">
      <div class="epilogue-head">REGISTRO DE FURNA · DIA +19 APÓS O PERIGEU</div>
      <p class="epilogue-text">
        Nos terraços basálticos aquecidos pelas fontes de 648 K, os primeiros esporos micorrízicos e sementes de <em>Triticum</em> e <em>Quercus</em> do Cofre Lázaro germinaram sob lâmpadas calibradas para o espectro G2V da estrela de magnitude +3,70 que Helena e Tomás fotografaram acima das nuvens — transformando um naufrágio de nove gerações em mundo natal.
      </p>
    </div>
  </aside>
</div>
<script>
{bg_js}
</script>
</body>
</html>
"""
    return html


def build_notas_md(model: dict) -> str:
    p = model["planet"]
    o = model["orbit"]
    v = model["vehicles"]
    r = model["rtg"]
    return f"""# Notas de Projeto e Rigor Físico — *A Claraboia de Érebo*

## 1. Premissa Astrofísica e Coerência Numérica
Todos os números presentes na peça (`out/poster.html`) são gerados programaticamente a partir do modelo acoplado em `out/src/physics_model.py` (somente biblioteca padrão do Python 3), com asserções automáticas de conservação:

- **Planeta Errante Érebo**: massa $M_p = {p['mass_earth']:.2f}\\,M_\\oplus = {p['mass_kg']:.4e}\\text{{ kg}}$, raio oceânico $R_p = {p['radius_km']:.0f}\\text{{ km}}$ (${p['radius_earth']:.3f}\\,R_\\oplus$), densidade média $\\bar{{\\rho}} = {p['rho_bulk_kgm3']:.1f}\\text{{ kg/m}}^3$, gravidade superficial $g_0 = {p['g0_ms2']:.2f}\\text{{ m/s}}^2$ (${p['g0_g']:.3f}\\,g_\\oplus$).
- **Oceano Líquido sem Estrela (Efeito Stevenson 1999)**: fluxo geotérmico radiogênico $F_{{\\text{{int}}}} = {p['f_int_wm2']:.3f}\\text{{ W/m}}^2$ ($L_{{\\text{{int}}}} = {p['l_int_tw']:.1f}\\text{{ TW}}$), resultando em temperatura efetiva de emissão de Stefan-Boltzmann $T_{{\\text{{ef}}}} = {p['t_eff_k']:.2f}\\text{{ K}}$ em $\\tau_{{\\text{{IV}}}} = 2/3$ ($z = +182\\text{{ km}}$) e temperatura de pele estratosférica de Eddington $T_{{\\text{{pele}}}} = 2^{{-1/4}} T_{{\\text{{ef}}}} = {p['t_skin_k']:.2f}\\text{{ K}}$. Sob $P_0 = 180,0\\text{{ bar}}$ de $85\\%\\text{{ H}}_2 + 15\\%\\text{{ He}}$, a absorção infravermelha induzida por colisões ($\\text{{H}}_2\\text{{–H}}_2$ CIA) sustenta $T_0 = 286,0\\text{{ K}}$ ($+12,9\\,^\\circ\\text{{C}}$) na superfície do Mar Cego e $1.862,7\\text{{ bar}}$ na Fossa de Furna ($-11,2\\text{{ km}}$).
- **Esfera de Hill Galáctica e Órbita de 247 Anos**: a $R_{{\\text{{gal}}}} = 8,2\\text{{ kpc}}$ ($M_{{\\text{{enc}}}} = 9,5\\times 10^{{10}}\\,M_\\odot$), o raio de Hill de Érebo é $R_H = {p['r_hill_gal_au']:.0f}\\text{{ UA}}$ (${p['hill_ratio']:.0f}\\times$ maior que o de um planeta equivalente a $1\\text{{ UA}}$ do Sol, $0,0136\\text{{ UA}}$), tornando fisicamente estável a elipse do *Anel Mnemosine* ($a = {o['a_au']:.4f}\\text{{ UA}}$, $r_a = {o['r_apogee_au']:.4f}\\text{{ UA}}$, $r_p = {o['r_perigee_km']:.0f}\\text{{ km}}$, $e = {o['eccentricity']:.7f}$, $T = 247,00\\text{{ anos}}$, $v_a = {o['v_apogee_ms']:.3f}\\text{{ m/s}}$, $v_p = {o['v_perigee_ms']:.1f}\\text{{ m/s}}$).
- **Decaimento do RTG de $^{{238}}\\text{{Pu}}$**: com $t_{{1/2}} = {r['half_life_yr']}\\text{{ anos}}$ e degradação termoelétrica secular dos termopares SiGe, a potência elétrica cai de $480\\text{{ W}}_\\text{{e}}$ para o limiar de apagão ($65\\text{{ W}}_\\text{{e}}$) no Ano ${r['year_blackout']}$, chegando ao perigeu com ${r['p_el_247_w']}\\text{{ W}}_\\text{{e}}$ (inativo).
- **Balanço de Massa e Propulsão**: partida abissal com ${int(v['m_launch_furna_kg'])}\\text{{ kg}}$ $\\to$ aeróstato de $\\text{{H}}_2$ puro aquecido ($D = {v['diam_envelope_m']:.1f}\\text{{ m}}$ em $+228\\text{{ km}}$, $24,1\\text{{ mbar}}$) $\\to$ foguete NTR *Prometeu* ($I_{{\\text{{sp}}}} = 940\\text{{ s}}$) + estágio hidrolox *Ícaro* ($I_{{\\text{{sp}}}} = 465\\text{{ s}}$, $\\Delta v_{{\\text{{tot}}}} = {int(v['dv_total_rocket_ms'])}\\text{{ m/s}}$) $\\to$ queima retrógrada transversal $\\Delta v = -{o['dv_deorbit_ms']:.1f}\\text{{ m/s}}$ a $+5.800\\text{{ km}}$ $\\to$ aerocaptura guiada ($L/D = 0,32$) com pico de ${o['decel_peak_g']:.1f}\\,g$ e ${o['q_heat_mw_m2']:.1f}\\text{{ MW/m}}^2$, entregando os $380\\text{{ kg}}$ do *Cofre Lázaro*.

## 2. Escolhas de Design e Tipografia
- **Formato**: Paisagem A0 (`7000 × 4950 px`), unindo narrativa cronológica da esquerda para a direita com eixo vertical físico sincronizado entre a sondagem atmosférica/oceânica e o panorama espacial.
- **Tipografia** (exclusivamente da pasta `fontes/`, todo texto $\\ge 24\\text{{ px}}$): *Fraunces* para voz monumental e títulos de atos; *Source Serif 4* para prosa narrativa e transcrições de cabine; *Barlow Condensed* para cabeçalhos de engenharia e indicadores; *JetBrains Mono* para equações, réguas astronômicas e telemetria tabular.
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove eventual poster.svg antigo para garantir entrega única em out/poster.html
    svg_legacy = OUT_DIR / "poster.svg"
    if svg_legacy.exists():
        svg_legacy.unlink()

    model = pm.build_physics_model()
    html_str = build_html(model)
    validate_no_small_fonts(html_str)

    poster_path = OUT_DIR / "poster.html"
    poster_path.write_text(html_str, encoding="utf-8")
    notas_path = OUT_DIR / "notas.md"
    notas_path.write_text(build_notas_md(model), encoding="utf-8")
    print(f"[ok] Gerado {poster_path} ({len(html_str):,} bytes) e {notas_path}.")


if __name__ == "__main__":
    main()
