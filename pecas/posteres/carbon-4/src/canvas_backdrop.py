#!/usr/bin/env python3
"""
Gera o script JavaScript determinístico (PRNG Mulberry32 com semente fixa) que
pinta sincronamente no <canvas id="backdrop" width="7000" height="4950">:
  1. Céu cósmico profundo sem estrela hospedeira, com a faixa da Via Láctea
     (18.500 estrelas com cores de corpo negro realistas + faixas escuras de poeira
     interestelar via ruído fBm multi-oitava).
  2. Extinção atmosférica física real de Beer-Lambert exp(-tau_opt(z)) na transição
     da Claraboia (z = 182 km, y = 1947 px), revelando gradualmente as estrelas!
  3. Bandas convectivas turbulentas da troposfera de H2-He (180 bar -> 1,4 bar),
     células de relâmpagos em z = +22 km e cisalhamento orto-para em z = +142 km.
  4. Coluna oceânica abissal do Mar Cego (0 a -11,2 km) e luminescência hidrotermal
     vulcânica da Fossa de Furna.
"""

from __future__ import annotations


def generate_backdrop_js() -> str:
    return r"""
(function() {
  const canvas = document.getElementById('backdrop');
  const ctx = canvas.getContext('2d', { alpha: false });
  const W = 7000, H = 4950;
  const PANO_BOT = 3620;
  const Y_VEIL = 1947;   // z = +182 km (tau_IR = 2/3)
  const Y_STALL = 2207;  // z = +142 km (platô orto-para)
  const Y_STORM = 2987;  // z = +22 km  (tempestades H2O/NH3)
  const Y_SEA = 3130;    // z = 0 km    (Mar Cego)
  const Y_FURNA = 3550;  // z = -11,2 km (Fossa de Furna)

  // PRNG determinístico Mulberry32
  function mulberry32(a) {
    return function() {
      let t = a += 0x6D2B79F5;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const rand = mulberry32(247182420);

  // Hash noise 2D rápido para nebulosas de poeira e bandas de H2
  const PERM = new Uint8Array(512);
  for (let i = 0; i < 256; i++) PERM[i] = i;
  for (let i = 255; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    const tmp = PERM[i]; PERM[i] = PERM[j]; PERM[j] = tmp;
  }
  for (let i = 0; i < 256; i++) PERM[i + 256] = PERM[i];

  function fade(t) { return t * t * t * (t * (t * 6 - 15) + 10); }
  function lerp(a, b, t) { return a + t * (b - a); }
  function vnoise(x, y) {
    const X = Math.floor(x) & 255, Y = Math.floor(y) & 255;
    const xf = x - Math.floor(x), yf = y - Math.floor(y);
    const u = fade(xf), v = fade(yf);
    const aa = PERM[PERM[X] + Y] / 255;
    const ab = PERM[PERM[X] + Y + 1] / 255;
    const ba = PERM[PERM[X + 1] + Y] / 255;
    const bb = PERM[PERM[X + 1] + Y + 1] / 255;
    return lerp(lerp(aa, ba, u), lerp(ab, bb, u), v);
  }
  function fbm(x, y, oct) {
    let val = 0, amp = 0.5, freq = 1.0;
    for (let i = 0; i < oct; i++) {
      val += amp * vnoise(x * freq, y * freq);
      freq *= 2.03;
      amp *= 0.5;
    }
    return val;
  }

  // 1. FUNDO BASE COMPLETO (COSMOS + ESTRATOSFERA + TROPOSFERA + OCEANO + ATLAS)
  const bgGrad = ctx.createLinearGradient(0, 0, 0, PANO_BOT);
  bgGrad.addColorStop(0.00, '#04060C');
  bgGrad.addColorStop(0.32, '#060A14');
  bgGrad.addColorStop(0.49, '#091324');
  bgGrad.addColorStop(0.538, '#10283E'); // Y_VEIL ~ 1947 (limiar criogênico 49,5 K)
  bgGrad.addColorStop(0.610, '#162C42'); // Y_STALL ~ 2207 (zona orto-para)
  bgGrad.addColorStop(0.750, '#1B2D39'); // troposfera densa de H2
  bgGrad.addColorStop(0.864, '#1D2930'); // base 180 bar sobre o Mar Cego
  bgGrad.addColorStop(0.866, '#081829'); // superfície do Mar Cego (Y_SEA = 3130)
  bgGrad.addColorStop(0.965, '#040C17'); // abismo oceânico
  bgGrad.addColorStop(1.000, '#09090E'); // crosta basáltica de Furna
  ctx.fillStyle = bgGrad;
  ctx.fillRect(0, 0, W, PANO_BOT);

  // Fundo da prancha técnica inferior (Atlas y = 3620..4950)
  const atlasGrad = ctx.createLinearGradient(0, PANO_BOT, 0, H);
  atlasGrad.addColorStop(0.0, '#090E17');
  atlasGrad.addColorStop(1.0, '#060910');
  ctx.fillStyle = atlasGrad;
  ctx.fillRect(0, PANO_BOT, W, H - PANO_BOT);

  // 2. FAIXA DIFUSA DA VIA LÁCTEA (CARINA-CENTAURO-SAGITÁRIO) ACIMA DE Y_VEIL
  // Renderizada em buffer intermediário de 1400 x 420 para performance e suavidade orgânica
  const mwW = 1400, mwH = 420;
  const mwCanvas = document.createElement('canvas');
  mwCanvas.width = mwW; mwCanvas.height = mwH;
  const mwCtx = mwCanvas.getContext('2d');
  const mwImg = mwCtx.createImageData(mwW, mwH);
  const mwData = mwImg.data;

  for (let py = 0; py < mwH; py++) {
    const wy = (py / mwH) * (Y_VEIL + 140);
    // Extinção de Beer-Lambert perto da Claraboia (y = 1947)
    const tauOpt = Math.exp((wy - (Y_VEIL - 28)) / 42.0) * 0.45;
    const trans = Math.exp(-tauOpt);
    if (trans < 0.01) continue;

    for (let px = 0; px < mwW; px++) {
      const wx = (px / mwW) * W;
      // Arco galáctico subindo suavemente da esquerda-centro (x=2800, y=1850) até direita-topo (x=6700, y=220)
      const galCenterY = 1960 - 0.36 * (wx - 2100) + 140 * Math.sin(wx / 1500.0);
      const distBand = (wy - galCenterY) / 310.0;
      const profile = Math.exp(-distBand * distBand * 1.45);
      if (profile < 0.02) continue;

      const nx = wx / 680.0, ny = wy / 680.0;
      const cloud = fbm(nx + 3.1, ny + 1.7, 5);
      const rift = fbm(nx * 2.1 + 9.4, ny * 2.1 + 4.2, 4);
      // Fenda escura de poeira molecular no equador galáctico
      const dustLane = Math.exp(-distBand * distBand * 11.0) * Math.max(0, (rift - 0.43) * 2.5);
      const lum = Math.max(0, profile * (0.45 + 0.95 * cloud) * (1.0 - 0.78 * dustLane)) * trans;

      // Bulbo mais quente dourado-âmbar à direita (Sagitário), azulado-prateado à esquerda (Carina)
      const warm = Math.max(0, Math.min(1, (wx - 3600) / 2800.0));
      const r = Math.min(255, Math.round(lum * (88 + 68 * warm)));
      const g = Math.min(255, Math.round(lum * (108 + 38 * warm)));
      const b = Math.min(255, Math.round(lum * (158 - 16 * warm)));
      const idx = (py * mwW + px) * 4;
      mwData[idx] = r;
      mwData[idx + 1] = g;
      mwData[idx + 2] = b;
      mwData[idx + 3] = Math.min(235, Math.round(lum * 220));
    }
  }
  mwCtx.putImageData(mwImg, 0, 0);
  ctx.save();
  ctx.globalCompositeOperation = 'screen';
  ctx.drawImage(mwCanvas, 940, 0, W - 940, Y_VEIL + 140);
  ctx.restore();

  // 3. 18.500 ESTRELAS INDIVIDUAIS COM CORES DE CORPO NEGRO E EXTINÇÃO DE BEER-LAMBERT
  const starColors = [
    [175, 201, 255], // O/B azul-quente
    [214, 228, 255], // A branco-azulado
    [248, 247, 255], // F branco
    [255, 237, 209], // G amarelo-solar
    [255, 210, 161], // K laranja
    [255, 178, 122]  // M vermelho-alaranjado
  ];
  const colorWeights = [0.04, 0.14, 0.24, 0.26, 0.20, 0.12];
  function pickStarColor() {
    let r = rand(), acc = 0;
    for (let i = 0; i < colorWeights.length; i++) {
      acc += colorWeights[i];
      if (r <= acc) return starColors[i];
    }
    return starColors[3];
  }

  for (let i = 0; i < 18500; i++) {
    const sx = 955 + rand() * (W - 1015);
    // Concentração maior ao longo do plano galáctico + fundo isotrópico
    let sy;
    if (rand() < 0.62) {
      const galCenterY = 1960 - 0.36 * (sx - 2100) + 140 * Math.sin(sx / 1500.0);
      const u1 = Math.max(1e-6, rand()), u2 = rand();
      const gauss = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
      sy = galCenterY + gauss * 255.0;
    } else {
      sy = 70 + rand() * (Y_VEIL + 60);
    }
    if (sy < 72 || sy > Y_VEIL + 55) continue;

    // Transmissão óptica exp(-tau) através da Claraboia!
    const tau = Math.exp((sy - (Y_VEIL - 22)) / 28.0) * 0.67;
    const trans = Math.exp(-tau);
    if (trans < 0.04) continue;

    // Reduz densidade de estrelas brilhantes atrás da manchete principal p/ máxima legibilidade
    const inMasthead = (sx > 1010 && sx < 3790 && sy > 95 && sy < 1020);
    const magRoll = rand();
    let radius = 0.65 + Math.pow(rand(), 4.2) * 2.8;
    let alpha = (0.22 + Math.pow(magRoll, 2.2) * 0.76) * trans;
    if (inMasthead) {
      radius *= 0.65;
      alpha *= 0.36;
    }

    const col = pickStarColor();
    ctx.fillStyle = `rgba(${col[0]},${col[1]},${col[2]},${alpha.toFixed(3)})`;
    ctx.beginPath();
    ctx.arc(sx, sy, radius, 0, Math.PI * 2);
    ctx.fill();

    // Halo difrativo sutil para estrelas de 1ª grandeza fora da manchete
    if (!inMasthead && radius > 2.55 && alpha > 0.65) {
      const glow = ctx.createRadialGradient(sx, sy, 0, sx, sy, radius * 4.8);
      glow.addColorStop(0, `rgba(${col[0]},${col[1]},${col[2]},${(alpha * 0.42).toFixed(3)})`);
      glow.addColorStop(1, `rgba(${col[0]},${col[1]},${col[2]},0)`);
      ctx.fillStyle = glow;
      ctx.beginPath();
      ctx.arc(sx, sy, radius * 4.8, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // 4. BANDAS TURBULENTAS DA TROPOSFERA DE H2-He (Y_VEIL = 1947 ATÉ Y_SEA = 3130)
  const atmW = 1200, atmH = 300;
  const atmCanvas = document.createElement('canvas');
  atmCanvas.width = atmW; atmCanvas.height = atmH;
  const atmCtx = atmCanvas.getContext('2d');
  const atmImg = atmCtx.createImageData(atmW, atmH);
  const atmData = atmImg.data;

  for (let py = 0; py < atmH; py++) {
    const wy = Y_VEIL - 30 + (py / atmH) * (Y_SEA - (Y_VEIL - 30));
    const depthFrac = Math.max(0, Math.min(1, (wy - Y_VEIL) / (Y_SEA - Y_VEIL)));
    // Intensifica cisalhamento perto de Y_STALL (2207) e tempestades em Y_STORM (2987)
    const stallBand = Math.exp(-Math.pow((wy - Y_STALL) / 72.0, 2));
    const stormBand = Math.exp(-Math.pow((wy - Y_STORM) / 68.0, 2));

    for (let px = 0; px < atmW; px++) {
      const wx = 955 + (px / atmW) * (W - 955);
      // Domain warping anisotrópico (cisalhamento zonal de hidrogênio)
      const warp = fbm(wx / 900.0, wy / 190.0, 4) * 2.4;
      const streak = fbm(wx / 420.0 + warp, wy / 58.0, 4);
      const idx = (py * atmW + px) * 4;

      // Matiz ciano-gelo no topo (49,5 K), violeta-aço na inversão orto-para, âmbar-petróleo na base 180 bar
      const r = Math.round(22 + 54 * depthFrac + 38 * stormBand * streak + 28 * stallBand * streak);
      const g = Math.round(58 + 26 * (1 - depthFrac) + 46 * stallBand * streak + 22 * stormBand * streak);
      const b = Math.round(88 + 48 * (1 - depthFrac) + 52 * stallBand * streak);
      const a = Math.round((0.12 + 0.24 * streak + 0.14 * stallBand) * 255 * Math.min(1, (wy - (Y_VEIL - 30)) / 55.0));

      atmData[idx] = Math.min(255, r);
      atmData[idx + 1] = Math.min(255, g);
      atmData[idx + 2] = Math.min(255, b);
      atmData[idx + 3] = Math.max(0, Math.min(130, a));
    }
  }
  atmCtx.putImageData(atmImg, 0, 0);
  ctx.drawImage(atmCanvas, 955, Y_VEIL - 30, W - 955, Y_SEA - (Y_VEIL - 30));

  // Brilho refrativo no horizonte da Claraboia (y = 1947, tau = 2/3)
  const veilGlow = ctx.createLinearGradient(0, Y_VEIL - 68, 0, Y_VEIL + 95);
  veilGlow.addColorStop(0.0, 'rgba(86, 207, 225, 0.00)');
  veilGlow.addColorStop(0.42, 'rgba(120, 226, 242, 0.20)');
  veilGlow.addColorStop(0.45, 'rgba(186, 246, 255, 0.34)');
  veilGlow.addColorStop(0.55, 'rgba(86, 207, 225, 0.14)');
  veilGlow.addColorStop(1.0, 'rgba(20, 52, 78, 0.00)');
  ctx.fillStyle = veilGlow;
  ctx.fillRect(955, Y_VEIL - 68, W - 955, 163);

  // Células difusas de relâmpagos de H2O/NH3 em z = +22 km (y ~ 2987)
  const stormCenters = [2180, 2520, 3980, 4420, 6120];
  for (const cx of stormCenters) {
    const lg = ctx.createRadialGradient(cx, Y_STORM, 4, cx, Y_STORM, 165);
    lg.addColorStop(0.0, 'rgba(255, 196, 112, 0.24)');
    lg.addColorStop(0.45, 'rgba(242, 132, 78, 0.08)');
    lg.addColorStop(1.0, 'rgba(242, 132, 78, 0.00)');
    ctx.fillStyle = lg;
    ctx.beginPath();
    ctx.arc(cx, Y_STORM, 165, 0, Math.PI * 2);
    ctx.fill();
  }

  // 5. LUMINESCÊNCIA HIDROTERMAL DA FOSSA DE FURNA (x ~ 1260, y = 3550)
  const furnaGlow = ctx.createRadialGradient(1290, Y_FURNA + 18, 12, 1290, Y_FURNA - 20, 420);
  furnaGlow.addColorStop(0.0, 'rgba(255, 126, 54, 0.52)');
  furnaGlow.addColorStop(0.32, 'rgba(242, 100, 68, 0.22)');
  furnaGlow.addColorStop(0.68, 'rgba(232, 185, 84, 0.06)');
  furnaGlow.addColorStop(1.0, 'rgba(8, 24, 41, 0.00)');
  ctx.fillStyle = furnaGlow;
  ctx.fillRect(955, Y_SEA, 900, PANO_BOT - Y_SEA);

  // Relevo basáltico abissal ao longo do fundo oceânico (y = 3545..3620)
  ctx.fillStyle = '#05070C';
  ctx.beginPath();
  ctx.moveTo(955, PANO_BOT);
  for (let x = 955; x <= W; x += 25) {
    // Fossa mais profunda em torno de Furna (x = 1260)
    const trench = 32 * Math.exp(-Math.pow((x - 1280) / 260, 2));
    const ridge = (fbm(x / 180.0, 7.3, 3) - 0.5) * 44;
    const yFloor = 3538 + trench + ridge;
    ctx.lineTo(x, yFloor);
  }
  ctx.lineTo(W, PANO_BOT);
  ctx.closePath();
  ctx.fill();
})();
""".strip()
