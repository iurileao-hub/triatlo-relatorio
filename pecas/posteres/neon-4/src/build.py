#!/usr/bin/env python3
"""
Gerador principal do infográfico 'O OLHO DE 550 UA'.
Produz o arquivo autocontido out/poster.html (4950 x 7000 px, proporção A0 retrato)
utilizando apenas a biblioteca padrão do Python 3 e fontes locais em ../fontes/.
"""

import os
import sys
import time

# Garantir importação dos módulos irmãos em out/src/
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

import physics as P
import svg_optics as OPT
import svg_scans as SCN


CSS = r"""
@font-face {
  font-family: "Fraunces";
  src: url("../fontes/Fraunces/Fraunces-Variable.ttf") format("truetype");
  font-weight: 100 900;
  font-style: normal;
}
@font-face {
  font-family: "Fraunces";
  src: url("../fontes/Fraunces/Fraunces-Italic-Variable.ttf") format("truetype");
  font-weight: 100 900;
  font-style: italic;
}
@font-face {
  font-family: "Source Serif 4";
  src: url("../fontes/SourceSerif4/SourceSerif4-Variable.ttf") format("truetype");
  font-weight: 200 900;
  font-style: normal;
}
@font-face {
  font-family: "Source Serif 4";
  src: url("../fontes/SourceSerif4/SourceSerif4-Italic-Variable.ttf") format("truetype");
  font-weight: 200 900;
  font-style: italic;
}
@font-face {
  font-family: "Archivo";
  src: url("../fontes/Archivo/Archivo-Variable.ttf") format("truetype");
  font-weight: 100 900;
  font-stretch: 62% 125%;
  font-style: normal;
}
@font-face {
  font-family: "Archivo";
  src: url("../fontes/Archivo/Archivo-Italic-Variable.ttf") format("truetype");
  font-weight: 100 900;
  font-stretch: 62% 125%;
  font-style: italic;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("../fontes/IBMPlexMono/IBMPlexMono-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("../fontes/IBMPlexMono/IBMPlexMono-Medium.ttf") format("truetype");
  font-weight: 500;
  font-style: normal;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("../fontes/IBMPlexMono/IBMPlexMono-SemiBold.ttf") format("truetype");
  font-weight: 600;
  font-style: normal;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("../fontes/IBMPlexMono/IBMPlexMono-Bold.ttf") format("truetype");
  font-weight: 700;
  font-style: normal;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("../fontes/IBMPlexMono/IBMPlexMono-Italic.ttf") format("truetype");
  font-weight: 400;
  font-style: italic;
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

html, body {
  width: 4950px;
  height: 7000px;
  overflow: hidden;
  background: #070B13;
  color: #F2EDE2;
  font-family: "Source Serif 4", serif;
  -webkit-font-smoothing: antialiased;
}

.poster {
  position: relative;
  width: 4950px;
  height: 7000px;
  overflow: hidden;
}

.bg-master {
  position: absolute;
  inset: 0;
  z-index: 0;
  pointer-events: none;
}

.content {
  position: relative;
  z-index: 1;
  width: 4950px;
  height: 7000px;
  padding: 118px 180px 92px 180px;
  display: flex;
  flex-direction: column;
}

/* Barra astrométrica superior */
.obs-topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 50px;
  padding-bottom: 14px;
  border-bottom: 2px solid #2A3D5E;
  font-family: "IBM Plex Mono", monospace;
  font-size: 26px;
  font-weight: 500;
  letter-spacing: 0.06em;
  color: #9FB1CE;
  font-variant-numeric: tabular-nums;
}
.obs-topbar .gold { color: #F4BA4E; font-weight: 700; }
.obs-topbar .teal { color: #3AD5C8; font-weight: 700; }
.tsub { font-size: 24px; vertical-align: -0.22em; line-height: 0; }

/* BANDA 1 — CABEÇALHO MONUMENTAL */
.band-1 {
  margin-top: 24px;
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.hero-split {
  display: flex;
  gap: 80px;
  align-items: stretch;
  height: 642px;
}

.hero-left {
  width: 2770px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 26px;
}

.kicker {
  font-family: "Archivo", sans-serif;
  font-stretch: 86%;
  font-weight: 700;
  font-size: 32px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #F4BA4E;
}

.hero-title {
  font-family: "Fraunces", serif;
  font-variation-settings: "opsz" 144, "SOFT" 20, "WONK" 0;
  font-weight: 700;
  font-size: 226px;
  line-height: 0.90;
  letter-spacing: -0.028em;
  color: #F5F0E6;
  margin-top: 8px;
}
.hero-title .accent {
  color: #F4BA4E;
  font-style: italic;
  font-variation-settings: "opsz" 144, "SOFT" 40, "WONK" 1;
}

.hero-deck {
  font-family: "Source Serif 4", serif;
  font-size: 41px;
  line-height: 1.32;
  font-weight: 400;
  color: #DCE5F2;
  margin-top: 16px;
  max-width: 2720px;
}

.prologue-cols {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 48px;
  padding-top: 22px;
  border-top: 1.5px solid #283C5C;
}

.prologue-cols p {
  font-size: 31px;
  line-height: 1.44;
  color: #C5D0E0;
}
.prologue-cols strong {
  color: #F5F0E6;
  font-weight: 600;
}

.hero-right {
  width: 1740px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: rgba(11, 18, 32, 0.90);
  border: 1.8px solid #273A59;
  border-radius: 10px;
  padding: 20px;
}

.panel-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.panel-label .tag {
  font-family: "Archivo", sans-serif;
  font-weight: 800;
  font-size: 28px;
  letter-spacing: 0.08em;
  color: #EA5F40;
  text-transform: uppercase;
}
.panel-label .sub {
  font-family: "IBM Plex Mono", monospace;
  font-size: 25px;
  color: #9FB1CE;
}

.kpi-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-top: 14px;
}
.kpi-box {
  background: #0B1424;
  border: 1.4px solid #223554;
  border-top: 4px solid #3AD5C8;
  border-radius: 5px;
  padding: 12px 16px;
}
.kpi-box.gold-top { border-top-color: #F4BA4E; }
.kpi-box.verm-top { border-top-color: #EA5F40; }
.kpi-box .k-lbl {
  font-family: "Archivo", sans-serif;
  font-weight: 700;
  font-size: 24px;
  letter-spacing: 0.05em;
  color: #8FA1BE;
  text-transform: uppercase;
}
.kpi-box .k-val {
  font-family: "IBM Plex Mono", monospace;
  font-weight: 700;
  font-size: 31px;
  color: #F5F0E6;
  margin-top: 4px;
  font-variant-numeric: tabular-nums;
}
.kpi-box .k-sub {
  font-family: "IBM Plex Mono", monospace;
  font-size: 24px;
  color: #9EB0CC;
  margin-top: 2px;
}

/* BANDA 2 — TRÍPTICO CENTRAL (ATO I | LENTE SOLAR | ATO II) */
.band-2 {
  margin-top: 32px;
  display: grid;
  grid-template-columns: 1420px 1630px 1420px;
  gap: 60px;
  height: 2220px;
  align-items: stretch;
}

.act-col {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 2220px;
}

.act-header {
  border-top: 4px solid #F4BA4E;
  padding-top: 16px;
}
.act-header.teal-rule { border-top-color: #3AD5C8; }
.act-header.verm-rule { border-top-color: #EA5F40; }

.act-kicker {
  font-family: "Archivo", sans-serif;
  font-weight: 800;
  font-size: 27px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #F4BA4E;
}
.act-header.teal-rule .act-kicker { color: #3AD5C8; }
.act-header.verm-rule .act-kicker { color: #EA5F40; }

.act-title {
  font-family: "Fraunces", serif;
  font-variation-settings: "opsz" 72, "SOFT" 25;
  font-weight: 600;
  font-size: 62px;
  line-height: 1.05;
  letter-spacing: -0.02em;
  color: #F5F0E6;
  margin-top: 6px;
}

.act-prose {
  font-family: "Source Serif 4", serif;
  font-size: 30px;
  line-height: 1.44;
  color: #C7D2E2;
  margin-top: 12px;
}
.act-prose strong { color: #F5F0E6; font-weight: 600; }
.act-prose .hi-gold { color: #F4BA4E; font-weight: 600; }
.act-prose .hi-teal { color: #3AD5C8; font-weight: 600; }
.act-prose .hi-verm { color: #EA5F40; font-weight: 600; }

.fig-block {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.fig-caption {
  font-family: "Archivo", sans-serif;
  font-size: 25px;
  line-height: 1.32;
  color: #9FB1CE;
}
.fig-caption strong {
  color: #F2EDE2;
  font-weight: 700;
}

/* BANDA 3 — ATO III: AS QUATRO VARREDURAS */
.band-3 {
  margin-top: 38px;
  display: flex;
  flex-direction: column;
  gap: 26px;
}

.band-header-wide {
  display: grid;
  grid-template-columns: 1680px 1fr;
  gap: 60px;
  align-items: end;
  border-top: 4px solid #3AD5C8;
  padding-top: 18px;
}
.band-header-wide.gold-rule { border-top-color: #F4BA4E; }

.band-title-lg {
  font-family: "Fraunces", serif;
  font-variation-settings: "opsz" 96, "SOFT" 25;
  font-weight: 600;
  font-size: 74px;
  line-height: 1.02;
  letter-spacing: -0.02em;
  color: #F5F0E6;
  margin-top: 6px;
}

.band-lead {
  font-family: "Source Serif 4", serif;
  font-size: 31px;
  line-height: 1.42;
  color: #CBD6E6;
}
.band-lead strong { color: #F5F0E6; }

.scans-row {
  display: grid;
  grid-template-columns: repeat(3, 1490px);
  gap: 60px;
}

.scan-card {
  display: flex;
  flex-direction: column;
  background: rgba(11, 18, 32, 0.90);
  border: 1.8px solid #243755;
  border-radius: 8px;
  overflow: hidden;
}

.scan-body {
  padding: 20px 26px 24px 26px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.scan-heading {
  font-family: "Fraunces", serif;
  font-weight: 600;
  font-size: 34px;
  color: #F5F0E6;
  line-height: 1.15;
}
.scan-text {
  font-family: "Source Serif 4", serif;
  font-size: 28px;
  line-height: 1.42;
  color: #C4D0E1;
}
.scan-text strong { color: #F5F0E6; }

/* Linha inferior da Banda 3: Hero Varredura IV + Narrativa & Enxame */
.scan4-split {
  display: grid;
  grid-template-columns: 2260px 2270px;
  gap: 60px;
  align-items: stretch;
  height: 920px;
}

.scan4-right {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 920px;
}

.discovery-story {
  background: rgba(12, 20, 35, 0.92);
  border: 1.8px solid #293F61;
  border-left: 6px solid #F4BA4E;
  border-radius: 8px;
  padding: 32px 38px;
  height: 538px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 24px;
}

.pull-quote {
  font-family: "Fraunces", serif;
  font-style: italic;
  font-variation-settings: "opsz" 72, "SOFT" 45;
  font-weight: 500;
  font-size: 44px;
  line-height: 1.24;
  color: #FFE5A3;
}

.story-divider {
  border-top: 1.5px solid #283F62;
  padding-top: 18px;
}

.story-cols {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 42px;
}
.story-cols p {
  font-size: 30px;
  line-height: 1.46;
  color: #C8D4E4;
}
.story-cols strong { color: #F5F0E6; }

/* BANDA 4 — ATO IV: A PONTE DE DUAS ESTRELAS & O ÚLTIMO REGISTRO */
.band-4 {
  margin-top: 40px;
  display: flex;
  flex-direction: column;
  gap: 26px;
}

.finale-split {
  display: grid;
  grid-template-columns: 2380px 2150px;
  gap: 60px;
  align-items: stretch;
  height: 742px;
}

.finale-left {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.finale-right {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 24px;
}

.telemetry-log {
  background: #060B12;
  border: 2px solid #2C4669;
  border-top: 5px solid #EA5F40;
  border-radius: 8px;
  padding: 24px 30px;
  font-family: "IBM Plex Mono", monospace;
  font-size: 26px;
  line-height: 1.54;
  color: #C7D5E8;
  font-variant-numeric: tabular-nums;
}
.telemetry-log .log-hdr {
  display: flex;
  justify-content: space-between;
  color: #EA5F40;
  font-weight: 700;
  font-size: 27px;
  padding-bottom: 10px;
  margin-bottom: 12px;
  border-bottom: 1.5px solid #1E314A;
}
.telemetry-log .k { color: #7F96B8; }
.telemetry-log .v-teal { color: #3AD5C8; font-weight: 700; }
.telemetry-log .v-gold { color: #F4BA4E; font-weight: 700; }
.telemetry-log .v-verm { color: #EA5F40; font-weight: 700; }

.epilogue-box {
  flex: 1;
  background: linear-gradient(135deg, rgba(16, 30, 48, 0.94) 0%, rgba(10, 22, 34, 0.96) 100%);
  border: 1.8px solid #284F5E;
  border-left: 6px solid #3AD5C8;
  border-radius: 8px;
  padding: 28px 34px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.epilogue-kicker {
  font-family: "Archivo", sans-serif;
  font-weight: 800;
  font-size: 26px;
  letter-spacing: 0.14em;
  color: #3AD5C8;
  text-transform: uppercase;
}
.epilogue-quote {
  font-family: "Fraunces", serif;
  font-style: italic;
  font-weight: 500;
  font-size: 38px;
  line-height: 1.25;
  color: #F5F0E6;
  margin: 8px 0;
}
.epilogue-text {
  font-family: "Source Serif 4", serif;
  font-size: 29px;
  line-height: 1.44;
  color: #C7D4E5;
}
.epilogue-text strong { color: #FFE5A3; }

/* Rodapé astrométrico */
.obs-footer {
  margin-top: auto;
  padding-top: 16px;
  border-top: 1.8px solid #243654;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: "IBM Plex Mono", monospace;
  font-size: 24px;
  color: #899BB8;
  font-variant-numeric: tabular-nums;
}
"""


def build_html():
    t0 = time.time()
    print("Gerando componentes SVG e renderizações planetárias 3D...")

    bg_svg       = OPT.svg_master_background()
    ir_svg       = OPT.svg_ir_spectrum()
    cone_svg     = OPT.svg_light_cone_timeline()
    lens_svg     = OPT.svg_central_gravitational_lens()
    traj_svg     = OPT.svg_sundiver_trajectory()
    prof_svg     = OPT.svg_perihelion_profile()
    probe_svg    = OPT.svg_probe_blueprint()
    ring_svg     = OPT.svg_einstein_ring_viewfinder()
    scale_svg    = OPT.svg_scale_comparison()
    psf_svg      = OPT.svg_psf_deconvolution()

    scan1_svg    = SCN.svg_scan_plate(0)
    scan2_svg    = SCN.svg_scan_plate(1)
    scan3_svg    = SCN.svg_scan_plate(2)
    scan4_svg    = SCN.svg_scan4_hero_glyph()
    swarm_svg    = SCN.svg_swarm_focal_plane()
    bridge_svg   = SCN.svg_double_lens_bridge()
    life_svg     = SCN.svg_mission_life_chart()

    print(f"Componentes gerados em {time.time() - t0:.2f} s. Montando out/poster.html...")

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="tela" content="4950x7000">
  <title>O Olho de 550 UA</title>
  <style>{CSS}</style>
</head>
<body>
<div class="poster">
  {bg_svg}
  <main class="content">

    <!-- BARRA ASTROMÉTRICA SUPERIOR -->
    <header class="obs-topbar">
      <div>ARQUIVO DE MISSÃO · <span class="gold">ENXAME OCULAR-550</span> · CRÔNICA DE 40 ANOS (2098–2138)</div>
      <div>ALVO: <span class="teal">HIP 118402 c (“ALBA”)</span> · 38,4 ANOS-LUZ (11,77 pc)</div>
      <div>EIXO FOCAL SOLAR: <span class="gold">547,74 – 712,4 UA</span></div>
    </header>

    <!-- ================================================================== -->
    <!-- BANDA 1: CABEÇALHO MONUMENTAL, A DESCOBERTA DE 2091 & CONE DE LUZ  -->
    <!-- ================================================================== -->
    <section class="band-1">
      <div class="hero-split">
        <div class="hero-left">
          <div>
            <div class="kicker">FOTOGRAFIA GRAVITACIONAL DE LONGO ALCANCE · PROJETO OCULAR-550</div>
            <h1 class="hero-title">O OLHO DE <span class="accent">550 UA</span></h1>
            <p class="hero-deck">
              Como usamos a gravidade do Sol como uma objetiva de 1,39 milhão de quilômetros para fotografar um mundo a 38,4 anos-luz — e o que surgiu quando a imagem finalmente entrou em foco.
            </p>
          </div>
          <div class="prologue-cols">
            <p>
              Em 2091, o interferômetro infravermelho <strong>Véritas L2</strong> analisou a atmosfera de <strong>Alba</strong> (HIP 118402 c), um planeta rochoso na zona habitável de uma anã laranja tranquila. Além de oxigênio e metano em desequilíbrio biológico, o espectro acusou dois gases impossíveis: <strong>CF₄ (7,79 µm)</strong> e <strong>SF₆ (10,55 µm)</strong> — moléculas sintéticas sem origem geológica conhecida.
            </p>
            <p>
              Não havia sinais de rádio. Para enxergar a superfície de Alba a 11 km por pixel através de 38,4 anos-luz, a física da difração exigiria um telescópio espacial com espelho de <strong>22.161 km de diâmetro</strong> — quase duas vezes o tamanho da Terra. Só existe uma lente dessa escala no Sistema Solar: <strong>o próprio Sol</strong>, cujo foco mínimo começa a 547,74 unidades astronômicas.
            </p>
          </div>
        </div>

        <div class="hero-right">
          <div class="panel-label">
            <span class="tag">O gatilho · Espectro de 2091</span>
            <span class="sub">Fótons emitidos em Alba no ano 2052</span>
          </div>
          {ir_svg}
          <div class="kpi-strip">
            <div class="kpi-box gold-top">
              <div class="k-lbl">Estrela K2V</div>
              <div class="k-val">0,76 M☉</div>
              <div class="k-sub">4.959 K · 0,34 L☉</div>
            </div>
            <div class="kpi-box">
              <div class="k-lbl">Planeta Alba</div>
              <div class="k-val">14.271 km</div>
              <div class="k-sub">1,12 R⊕ · 1,10 g</div>
            </div>
            <div class="kpi-box">
              <div class="k-lbl">Órbita &amp; Clima</div>
              <div class="k-val">185,1 dias</div>
              <div class="k-sub">0,58 UA · 1,01 S⊕</div>
            </div>
            <div class="kpi-box verm-top">
              <div class="k-lbl">Foco Estelar</div>
              <div class="k-val">449,8 UA</div>
              <div class="k-sub">z₀ de HIP 118402</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Cone de luz causal ligando Terra e Alba -->
      <div>
        {cone_svg}
      </div>
    </section>

    <!-- ================================================================== -->
    <!-- BANDA 2: TRÍPTICO MONUMENTAL (ATO I | LENTE SOLAR | ATO II)        -->
    <!-- ================================================================== -->
    <section class="band-2">

      <!-- COLUNA ESQUERDA: ATO I — A MANOBRA IMPOSSÍVEL -->
      <div class="act-col">
        <div class="act-header verm-rule">
          <div class="act-kicker">Ato I · Astrodinâmica Sundiver (2098–2129)</div>
          <h2 class="act-title">Caindo no Sol para escapar dele</h2>
          <p class="act-prose">
            À velocidade da Voyager 1 (3,6 UA/ano), alcançar 550 UA levaria <strong>153 anos</strong>. Para chegar em uma única geração, o enxame de nove sondas <strong>Ocular-550</strong> mergulhou em Júpiter em 2100 para anular sua velocidade orbital e despencar quase em linha reta rumo à coroa solar. No periélio a <span class="hi-verm">4,5 R☉ (3,13 milhões km)</span>, sob fluxo de 3,11 MW/m² e escudo a <span class="hi-verm">2.542 K</span>, cada sonda disparou uma queima Oberth de 3,44 km/s e abriu uma vela de malha de carbono de <strong>14.400 m²</strong> (β = 0,085). O resultado: escape hiperbólico a <span class="hi-teal">19,84 UA/ano</span> — mas <strong>sem combustível para frear</strong>.
          </p>
        </div>

        <div class="fig-block">
          {traj_svg}
          <div class="fig-caption"><strong>Trajetória heliocêntrica (fora de escala):</strong> a queda retrógrada de Júpiter ao periélio dura 2,11 anos; o cruzeiro até 550 UA leva 27,7 anos.</div>
        </div>

        <div class="fig-block">
          {prof_svg}
          <div class="fig-caption"><strong>Efeito Oberth + vela fotônica:</strong> acelerar no fundo do poço gravitacional converte Δv = 3,44 km/s e pressão de radiação em v∞ = 94,05 km/s.</div>
        </div>

        <div class="fig-block">
          {probe_svg}
          <div class="fig-caption"><strong>Arquitetura de uma sonda Ocular:</strong> nove unidades idênticas garantem redundância, subtração simultânea da coroa e varredura paralela.</div>
        </div>
      </div>

      <!-- COLUNA CENTRAL: PEÇA MONUMENTAL DA LENTE GRAVITACIONAL SOLAR -->
      <div>
        {lens_svg}
      </div>

      <!-- COLUNA DIREITA: ATO II — O SOL COMO OBJETIVA -->
      <div class="act-col">
        <div class="act-header teal-rule">
          <div class="act-kicker">Ato II · Relatividade Geral e Óptica (550 UA)</div>
          <h2 class="act-title">A objetiva de 1,39 milhão de km</h2>
          <p class="act-prose">
            Pela Relatividade Geral, a massa do Sol encurva raios de luz que tangenciam sua fotosfera em <strong>1,751 segundo de arco</strong>, concentrando-os a partir de <span class="hi-gold">547,74 UA</span> numa linha cáustica que se estende ao infinito. No eixo óptico, o Sol amplifica a luz de Alba em <span class="hi-teal">2,12 × 10¹¹ vezes</span> (7,8 × 10⁸× em média sobre o espelho de 1,2 m). O preço é duplo: cada pixel chega misturado ao brilho ofuscante da coroa solar e borrado por anéis de difração de Bessel <strong>J₀²</strong> que só podem ser desfeitos combinando medições das nove sondas.
          </p>
        </div>

        <div class="fig-block">
          {ring_svg}
          <div class="fig-caption"><strong>Visor coronográfico em 610 UA:</strong> o disco ocultador tampa a fotosfera solar para revelar o fio luminoso do Anel de Einstein contendo a luz de Alba.</div>
        </div>

        <div class="fig-block">
          {scale_svg}
          <div class="fig-caption"><strong>Por que não construir um telescópio maior?</strong> Para igualar os 11 km/px da Varredura IV sem a gravidade solar seria preciso um espelho 1,74× maior que a Terra.</div>
        </div>

        <div class="fig-block">
          {psf_svg}
          <div class="fig-caption"><strong>Deconvolução da função de espalhamento (PSF):</strong> como a cauda de J₀² decai lentamente em 1/ρ, cada pixel precisa de integração longa e calibração precisa.</div>
        </div>
      </div>

    </section>

    <!-- ================================================================== -->
    <!-- BANDA 3: ATO III — AS QUATRO VARREDURAS DO PLANO FOCAL (2130–2138) -->
    <!-- ================================================================== -->
    <section class="band-3">
      <div class="band-header-wide">
        <div>
          <div class="act-kicker" style="color:#3AD5C8;">Ato III · A Reconstrução Progressiva em Queda Livre (565 → 712 UA)</div>
          <h2 class="band-title-lg">Quatro retratos em queda livre</h2>
        </div>
        <p class="band-lead">
          Sem motor de frenagem, o enxame Ocular cai para fora do Sistema Solar a <strong>19,84 UA por ano</strong>. Paradoxalmente, a fuga melhora a câmera: quanto maior a distância <em>z</em>, mais longe da coroa turbulenta passam os raios (<em>b</em> sobe de 1,02 para 1,14 R☉) e maior fica a imagem fantasma projetada no espaço (3,32 → 4,18 km). Os fótons coletados entre 2130 e 2138 deixaram Alba entre <strong>2092 e 2099</strong> — exatamente os anos em que a humanidade construía a frota.
        </p>
      </div>

      <!-- Varreduras I, II e III -->
      <div class="scans-row">
        <article class="scan-card">
          {scan1_svg}
          <div class="scan-body">
            <h3 class="scan-heading">I. Um mundo vivo emerge do ruído</h3>
            <p class="scan-text">
              A 565 UA, o anel de Einstein ainda raspa a coroa interna (1,02 R☉). Mesmo sob ruído severo, a primeira deconvolução revela oceanos azul-petróleo, calotas polares e dois continentes sob luz alaranjada.
            </p>
          </div>
        </article>

        <article class="scan-card">
          {scan2_svg}
          <div class="scan-body">
            <h3 class="scan-heading">II. Litorais discretos — e uma mancha clara</h3>
            <p class="scan-text">
              A 610 UA, o ruído coronal cai 64%. O lado noturno surpreende: <strong>não há megacidades ofuscantes</strong>, apenas pontos costeiros tênues. Mas no platô escuro a oeste (albedo 0,07) brilha uma anomalia clara sem nuvens.
            </p>
          </div>
        </article>

        <article class="scan-card">
          {scan3_svg}
          <div class="scan-body">
            <h3 class="scan-heading">III. Geometria que a natureza não desenha</h3>
            <p class="scan-text">
              A 662 UA (18 km/px), a mancha ocidental quebra a escala fractal da geologia: linhas retas, simetria concêntrica e <strong>640 km</strong> cravados no basalto. As sondas gastam o xenônio restante no zoom final.
            </p>
          </div>
        </article>
      </div>

      <!-- Varredura IV (Hero Zoom) + Decifração & Enxame -->
      <div class="scan4-split">
        <div>
          {scan4_svg}
        </div>
        <div class="scan4-right">
          <div class="discovery-story">
            <div>
              <div class="act-kicker" style="color:#F4BA4E;">A Revelação de Janeiro de 2138</div>
              <p class="pull-quote" style="margin-top:10px;">
                “Eles não gritaram no rádio por séculos. Deixaram um farol silencioso que só quem domina a gravidade da própria estrela consegue ler.”
              </p>
            </div>
            <div class="story-divider">
              <div class="story-cols">
                <p>
                  A cronologia do cone de luz encaixou-se com precisão fria: a luz da Terra industrial de 1976 atingiu Alba em <strong>2014</strong>. Com sua própria lente estelar a 450 UA, os astrônomos de Alba nos viram muito antes de olharmos para eles — mas não transmitiram ondas de rádio para todo o céu.
                </p>
                <p>
                  Em vez disso, em <strong>2052</strong>, liberaram um traço duradouro de <strong>CF₄ e SF₆</strong> para atrair nossos espectrômetros e esculpiram na rocha vulcânica um <strong>alvo de calibração de 640 km</strong>. O monumento não traz palavras: entrega a chave de um canal óptico já aceso atrás de sua estrela.
                </p>
              </div>
            </div>
          </div>

          <div>
            {swarm_svg}
          </div>
        </div>
      </div>
    </section>

    <!-- ================================================================== -->
    <!-- BANDA 4: ATO IV — A PONTE DE DUAS ESTRELAS & O ÚLTIMO REGISTRO     -->
    <!-- ================================================================== -->
    <section class="band-4">
      <div class="band-header-wide gold-rule">
        <div>
          <div class="act-kicker" style="color:#F4BA4E;">Ato IV · Enlace Óptico de Lente Dupla (712 UA · Janeiro de 2138)</div>
          <h2 class="band-title-lg">A ponte que sempre esteve lá</h2>
        </div>
        <p class="band-lead">
          Quando <strong>Ocular-03</strong> sintonizou seu filtro estreito em <strong>1.610,27 nm</strong> (λ<span class="tsub">HI</span> / 2¹⁷) e alinhou-se ao eixo exato do Anel de Einstein, o céu respondeu. Duas estrelas separadas por 38,4 anos-luz atuam em série como um par de antenas gravitacionais: um modesto laser contínuo de <strong>1 watt</strong> estacionado a 450 UA atrás de HIP 118402 entrega <strong>4,43 × 10⁷ fótons por segundo</strong> no espelho de 1,2 m da sonda agonizante.
        </p>
      </div>

      <!-- Esquema full-width da Ponte de Lente Dupla -->
      <div>
        {bridge_svg}
      </div>

      <!-- Final: Curva de Vida da Missão + Último Registro & Epílogo -->
      <div class="finale-split">
        <div class="finale-left">
          {life_svg}
          <div class="kpi-strip" style="margin-top:0;">
            <div class="kpi-box gold-top">
              <div class="k-lbl">Duração da Odisseia</div>
              <div class="k-val">40 anos</div>
              <div class="k-sub">Mar 2098 → Jan 2138</div>
            </div>
            <div class="kpi-box">
              <div class="k-lbl">Trava na Ponte</div>
              <div class="k-val">19d 14h</div>
              <div class="k-sub">470 horas contínuas</div>
            </div>
            <div class="kpi-box">
              <div class="k-lbl">Dados Decodificados</div>
              <div class="k-val">13,54 GB</div>
              <div class="k-sub">64,0 kbit/s · PPM-16</div>
            </div>
            <div class="kpi-box verm-top">
              <div class="k-lbl">Atraso Final Terra</div>
              <div class="k-val">4,11 dias</div>
              <div class="k-sub">4d 02h 45m · 106,6 bi km</div>
            </div>
          </div>
        </div>

        <div class="finale-right">
          <div class="telemetry-log">
            <div class="log-hdr">
              <span>ÚLTIMO REGISTRO DE TELEMETRIA · OCULAR-03</span>
              <span>23 JAN 2138 · 18:42 UTC</span>
            </div>
            <div><span class="k">DISTÂNCIA HELIOCÊNTRICA:</span> <span class="v-gold">712,41 UA</span> &nbsp;|&nbsp; <span class="k">VELOCIDADE RADIAL:</span> 94,06 km/s</div>
            <div><span class="k">PORTADORA DETECTADA:</span> <span class="v-teal">1.610,27 nm (λ<span class="tsub">HI</span>/2¹⁷)</span> &nbsp;|&nbsp; <span class="k">FLUXO:</span> 5,46 pW</div>
            <div><span class="k">TAXA ÚTIL / VOLUME:</span> <span class="v-teal">64,0 kbit/s</span> · <span class="v-teal">13,54 GB</span> (19d 14h de trava contínua)</div>
            <div><span class="k">ENERGIA RTG Pu-238:</span> 91,0 W<span class="tsub">e</span> &nbsp;|&nbsp; <span class="k">RESERVA XENÔNIO:</span> <span class="v-verm">0,00% (ESGOTADA)</span></div>
            <div><span class="k">DERIVA DO EIXO CÁUSTICO:</span> <span class="v-verm">+412 m</span> → PERDA DE TRAVA ÓPTICA · SILÊNCIO CORONAL.</div>
          </div>

          <div class="epilogue-box">
            <div class="epilogue-kicker">Epílogo · 27 de Janeiro de 2138 (4,11 dias depois, na Terra)</div>
            <p class="epilogue-quote">
              “Partimos para fotografar estranhos — e descobrimos que o universo já havia construído uma lente esperando que chegássemos ao foco.”
            </p>
            <p class="epilogue-text">
              Ocular-03 seguiu sem freio rumo à Nuvem de Oort, levando seus espelhos frios para o escuro perpétuo. Quatro dias depois, os receptores ópticos da Terra concluíram a descarga dos <strong>13,54 gigabytes</strong> — catálogos estelares, protocolos de alinhamento e a carta astronômica de um vizinho paciente. A próxima frota, <strong>Ponte&#8209;II</strong>, não será uma câmera em queda livre: já conhecemos o milímetro exato no espaço onde dois sóis se escutam.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- RODAPÉ ASTROMÉTRICO -->
    <footer class="obs-footer">
      <div>FÍSICA (CODATA/IAU): r<span class="tsub">s</span>(Sol) = 2.953,3 m · z₀ = 547,74 UA · z₀(HIP 118402) = 449,80 UA · λ = λ<span class="tsub">HI</span>/2¹⁷ = 1.610,27 nm</div>
      <div>EXTRAPOLAÇÕES EXPLÍCITAS: coronógrafo 10⁻⁶ · vela carbono 16,7 g/m² · ganho coronal K2V G<span class="tsub">ef</span> = 10⁴ · A0 (4950 × 7000 px)</div>
    </footer>

  </main>
</div>
</body>
</html>
"""

    out_path = os.path.abspath(os.path.join(SRC_DIR, "..", "poster.html"))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    size_kb = os.path.getsize(out_path) / 1024.0
    print(f"Sucesso! Gerado {out_path} ({size_kb:.1f} KB) em {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    build_html()
