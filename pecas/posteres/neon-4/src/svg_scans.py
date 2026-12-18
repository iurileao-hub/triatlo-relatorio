#!/usr/bin/env python3
"""
Motor procedural de renderização planetária 3D (biblioteca padrão Python 3:
math, struct, zlib, base64) + diagramas SVG das Zonas 3 e 4 do pôster
'O OLHO DE 550 UA'.
Todas as imagens planetárias são sintetizadas pixel a pixel por projeção
ortográfica esférica consistente (mesma geografia em todas as 4 varreduras).
"""

import base64
import math
import random
import struct
import zlib
import physics as P

# Paleta compartilhada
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


def fmt_pt(val, dec=2):
    """Formata número no padrão brasileiro (vírgula decimal, ponto de milhar)."""
    s = f"{val:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ssub(text):
    """Subscrito tipográfico SVG com corpo mínimo garantido de 24 px."""
    return f'<tspan baseline-shift="-22%" font-size="24">{text}</tspan>'


# =============================================================================
# 1. CODIFICADOR PNG PURO (STDLIB: struct + zlib + base64)
# =============================================================================
def encode_png_rgba(width, height, rgba_rows):
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack("!I", len(data)) + c + struct.pack("!I", zlib.crc32(c) & 0xFFFFFFFF)

    raw = bytearray()
    for row in rgba_rows:
        raw.append(0)
        raw.extend(row)

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), level=6))
    png += chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


# =============================================================================
# 2. MODELO ESFÉRICO CONSISTENTE DO PLANETA ALBA (HIP 118402 c)
# =============================================================================
_OCTAVES = [
    (1.0,  1.00, (1.13, 0.71, -0.89, 0.4)),
    (2.1,  0.52, (-1.41, 1.87, 0.63, 1.7)),
    (4.3,  0.27, (2.31, -1.19, 2.05, 3.1)),
    (8.7,  0.14, (-3.17, 2.71, -2.83, 0.9)),
    (17.5, 0.07, (4.09, 3.53, 4.41, 2.2)),
]

def fbm3(x, y, z, octaves=5):
    val = 0.0
    for i in range(octaves):
        freq, amp, (a, b, c, ph) = _OCTAVES[i]
        u = x * freq
        v = y * freq
        w = z * freq
        s1 = math.sin(u * a + v * b + ph) * math.cos(v * c - w * a + ph * 0.7)
        s2 = math.sin(w * b + u * c + ph * 1.3) * math.cos(u * b - w * c - ph)
        val += amp * (0.55 * s1 + 0.45 * s2)
    return val


def alba_elevation_and_biomes(lat, lon, high_detail=True):
    clat = math.cos(lat)
    sx = clat * math.sin(lon)
    sy = math.sin(lat)
    sz = clat * math.cos(lon)

    octs = 5 if high_detail else 3
    n = fbm3(sx * 1.35 + 0.4, sy * 1.35 - 0.2, sz * 1.35 + 0.7, octs)

    d_basalt = math.hypot(lat - 0.21, (lon + 0.34) * clat)
    basalt_bump = 0.56 * math.exp(-((d_basalt / 0.38) ** 2))

    d_east = math.hypot(lat + 0.16, (lon - 0.50) * clat)
    east_bump = 0.48 * math.exp(-((d_east / 0.46) ** 2))

    d_south = math.hypot(lat + 0.58, (lon + 0.20) * clat)
    south_bump = 0.36 * math.exp(-((d_south / 0.30) ** 2))

    elev = n * 0.44 + basalt_bump + east_bump + south_bump - 0.24
    basalt_mask = math.exp(-((d_basalt / 0.175) ** 4))

    lon_swirl = lon + 0.55 * math.sin(lat * 4.5)
    c_raw = fbm3(math.cos(lat) * math.sin(lon_swirl) * 2.3 + 2.1,
                 math.sin(lat) * 3.1,
                 math.cos(lat) * math.cos(lon_swirl) * 2.3 - 1.4,
                 4 if high_detail else 3)
    cloud = max(0.0, (c_raw - 0.14) * 1.75) * (1.0 - 0.88 * basalt_mask)
    cloud = min(1.0, cloud)
    return elev, basalt_mask, cloud


def glyph_albedo_at(u_km, v_km):
    """
    Intensidade [0..1] do Glifo de Sílica de 640 km na Planície de Basalto:
    - Anel externo R = 320 km (diâmetro 640 km) -> referência Sol (547,74 UA)
    - Anel médio   R = 262,8 km (= 320 * 449,8 / 547,74) -> foco HIP 118402 (449,80 UA)
    - Anel interno R = 148 km -> calibrador central
    - Eixo antissolar + seta eclíptica em u = +355 km
    - 17 barras verticais binárias (λ_HI / 2^17 = 1.610,3 nm) em v = ±180..±222 km
    """
    r = math.hypot(u_km, v_km)
    val = 0.0

    for r_ring, half_w in [(320.0, 10.5), (262.8, 9.5), (148.0, 8.5)]:
        d = abs(r - r_ring)
        if d < half_w:
            val = max(val, 1.0 - (d / half_w) ** 2)

    if r < 24.0:
        val = max(val, 1.0 - (r / 24.0) ** 2)

    if abs(v_km) < 7.5 and -318.0 < u_km < 385.0:
        val = max(val, 0.96 * (1.0 - (abs(v_km) / 7.5) ** 2))
    # Seta eclíptica marcante a leste
    if 325.0 < u_km < 395.0:
        wing = (395.0 - u_km) * 0.65
        if abs(abs(v_km) - wing) < 9.0 and abs(v_km) < 52.0:
            val = max(val, 0.98)

    # 17 barras binárias dentro do anel médio (lado superior e inferior)
    if -195.0 <= u_km <= 195.0 and 174.0 <= abs(v_km) <= 220.0:
        idx_f = (u_km + 176.0) / 22.0
        idx_n = round(idx_f)
        if 0 <= idx_n <= 16:
            dx_bar = abs(u_km - (-176.0 + idx_n * 22.0))
            bar_w = 5.8 if idx_n % 4 != 0 else 7.6
            if dx_bar < bar_w:
                val = max(val, 0.96)

    # Marcas cardinais verticais
    if abs(u_km) < 8.0 and (145.0 < abs(v_km) < 322.0):
        if abs(v_km) < 168.0 or abs(v_km) > 226.0:
            val = max(val, 0.88)

    return min(1.0, val)


def render_alba_disk_png(size, pixel_block, coronal_noise, show_glyph_strength, night_glow=False, seed=1):
    rng = random.Random(seed)
    lx, ly, lz = -0.58, 0.24, 0.78
    lnorm = math.sqrt(lx*lx + ly*ly + lz*lz)
    lx, ly, lz = lx/lnorm, ly/lnorm, lz/lnorm

    cx = size / 2.0
    cy = size / 2.0
    rad = size * 0.445
    r_km = P.R_ALBA / 1000.0

    grid_n = max(24, int(round(size / pixel_block)))
    grid = [[(0, 0, 0, 0)] * grid_n for _ in range(grid_n)]

    for gy in range(grid_n):
        ny = ((gy + 0.5) / grid_n * size - cy) / rad
        for gx in range(grid_n):
            nx = ((gx + 0.5) / grid_n * size - cx) / rad
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                grid[gy][gx] = (0, 0, 0, 0)
                continue
            nz = math.sqrt(max(0.0, 1.0 - r2))
            lat = math.asin(max(-1.0, min(1.0, -ny)))
            lon = math.atan2(nx, nz)

            elev, basalt_mask, cloud = alba_elevation_and_biomes(lat, lon, high_detail=(pixel_block <= 3))

            ndotl = nx * lx + (-ny) * ly + nz * lz
            day = max(0.0, ndotl)
            twilight = math.exp(-((ndotl + 0.04) / 0.14) ** 2) * 0.28

            abs_lat = abs(lat)
            if abs_lat > 1.18 + 0.08 * elev:
                sr, sg, sb = 224, 236, 244
            elif elev < 0.0:
                depth = min(1.0, -elev / 0.45)
                sr = int(18 + (1 - depth) * 28)
                sg = int(58 + (1 - depth) * 86)
                sb = int(96 + (1 - depth) * 78)
                hx, hy, hz = lx, ly, lz + 1.0
                hnorm = math.sqrt(hx*hx + hy*hy + hz*hz)
                spec = max(0.0, (nx*hx + (-ny)*hy + nz*hz) / hnorm) ** 22
                sr = min(255, int(sr + spec * 75))
                sg = min(255, int(sg + spec * 88))
                sb = min(255, int(sb + spec * 90))
            else:
                if elev < 0.14:
                    sr, sg, sb = 46, 102, 86
                elif elev < 0.34:
                    t = (elev - 0.14) / 0.20
                    sr = int(46 + t * 112)
                    sg = int(102 + t * 28)
                    sb = int(86 - t * 14)
                else:
                    sr, sg, sb = 166, 134, 96

                if basalt_mask > 0.05:
                    sr = int(sr * (1 - basalt_mask) + 26 * basalt_mask)
                    sg = int(sg * (1 - basalt_mask) + 30 * basalt_mask)
                    sb = int(sb * (1 - basalt_mask) + 38 * basalt_mask)

            if show_glyph_strength > 0.0 and basalt_mask > 0.15:
                u_km = (lon + 0.34) * math.cos(0.21) * r_km
                v_km = (lat - 0.21) * r_km
                if abs(u_km) < 420 and abs(v_km) < 420:
                    g_val = glyph_albedo_at(u_km, v_km) * show_glyph_strength
                    if g_val > 0.01:
                        sr = int(sr * (1 - g_val) + 245 * g_val)
                        sg = int(sg * (1 - g_val) + 242 * g_val)
                        sb = int(sb * (1 - g_val) + 230 * g_val)

            if cloud > 0.02:
                cr, cg, cb = 244, 240, 232
                sr = int(sr * (1 - cloud * 0.78) + cr * cloud * 0.78)
                sg = int(sg * (1 - cloud * 0.78) + cg * cloud * 0.78)
                sb = int(sb * (1 - cloud * 0.78) + cb * cloud * 0.78)

            limb = (1.0 - nz) ** 2.6
            illum = 0.045 + 1.08 * (day ** 0.85)
            fr = sr * illum * 1.04 + twilight * 92 + limb * day * 55
            fg = sg * illum * 0.99 + twilight * 46 + limb * day * 115
            fb = sb * illum * 0.94 + twilight * 28 + limb * day * 155

            if night_glow and ndotl < -0.02 and 0.0 <= elev < 0.11:
                city_n = fbm3(nx * 14.0, ny * 14.0, nz * 14.0, 2)
                if city_n > 0.17:
                    glow = (city_n - 0.17) * 4.2 * min(1.0, (-ndotl + 0.02) * 3.8)
                    fr += glow * 255
                    fg += glow * 176
                    fb += glow * 72

            if coronal_noise > 0:
                ring_art = math.sin(math.sqrt(r2) * 34.0) * coronal_noise * 18.0
                n_val = rng.gauss(0, coronal_noise * 36.0) + ring_art
                fr += n_val * 1.15
                fg += n_val * 0.95
                fb += n_val * 0.68

            grid[gy][gx] = (
                max(0, min(255, int(fr))),
                max(0, min(255, int(fg))),
                max(0, min(255, int(fb))),
                255,
            )

    rows = []
    for y in range(size):
        row = bytearray(size * 4)
        ny = (y + 0.5 - cy) / rad
        gy = min(grid_n - 1, int(y * grid_n / size))
        for x in range(size):
            nx = (x + 0.5 - cx) / rad
            r = math.sqrt(nx * nx + ny * ny)
            idx = x * 4
            if r <= 1.0:
                gx = min(grid_n - 1, int(x * grid_n / size))
                pr, pg, pb, pa = grid[gy][gx]
                alpha = int(255 * max(0.0, (1.0 - r) / 0.015)) if r > 0.985 else pa
                row[idx] = pr
                row[idx + 1] = pg
                row[idx + 2] = pb
                row[idx + 3] = alpha
            elif r < 1.075:
                nd = nx * lx + (-ny) * ly
                if nd > -0.25:
                    h_fac = ((1.075 - r) / 0.075) ** 2.2 * max(0.0, (nd + 0.25) / 1.25)
                    row[idx] = 85
                    row[idx + 1] = 195
                    row[idx + 2] = 220
                    row[idx + 3] = min(255, int(h_fac * 110))
        rows.append(row)

    return encode_png_rgba(size, size, rows)


def render_glyph_closeup_png(width=670, height=310):
    """
    Mapa cartométrico 11 km/px (Varredura IV) da Planície de Basalto.
    span_y = 770 km (-385..+385 km) -> o anel externo de 640 km (R=320 km)
    cabe 100% INTEIRO dentro do quadro com margens topográficas generosas!
    """
    rng = random.Random(2138)
    span_y = 770.0
    span_x = span_y * (width / height)  # ~1664 km (-832..+832 km)
    rows = []
    albedo_profile = []

    # Crateras vulcânicas sutis na borda da bacia de basalto para realismo geológico
    craters = [(-510, 175, 58), (-445, -190, 42), (520, -145, 64), (480, 210, 48), (-290, 310, 32)]

    transect_y = int(round(height * (0.5 - 95.0 / span_y)))  # corta os 3 anéis em v = +95 km!
    for y in range(height):
        row = bytearray(width * 4)
        v_km = (0.5 - (y + 0.5) / height) * span_y
        is_transect = (y == transect_y)
        for x in range(width):
            u_km = ((x + 0.5) / width - 0.5) * span_x

            t1 = fbm3(u_km * 0.0032 + 1.2, v_km * 0.0032 - 0.7, 0.85, 4)
            t2 = fbm3(u_km * 0.011 - 2.0, v_km * 0.011 + 1.1, -0.4, 3)
            ridge = t1 * 0.65 + t2 * 0.35

            # Relevo de borda de crateras sutis
            crater_shade = 0.0
            for cu, cv, cr in craters:
                dc = math.hypot(u_km - cu, v_km - cv)
                if abs(dc - cr) < 12.0:
                    crater_shade += (1.0 - abs(dc - cr) / 12.0) * ((u_km - cu) / (dc + 1e-5)) * 0.25

            # Bacia elíptica de basalto escuro envolvendo todo o monumento de 640 km
            dist_c = math.hypot(u_km * 0.68, v_km * 1.02)
            basin = 1.0 / (1.0 + math.exp((dist_c - 395.0) / 48.0))

            alb_nat = (0.070 + 0.022 * ridge) * basin + (0.23 + 0.05 * ridge) * (1.0 - basin)

            g = glyph_albedo_at(u_km, v_km)
            dust = 0.91 + 0.09 * math.sin(u_km * 0.035 + v_km * 0.025)
            albedo = alb_nat * (1.0 - g) + (0.86 * dust) * g
            albedo = max(0.04, min(0.92, albedo + rng.gauss(0, 0.007)))

            if is_transect and x % 2 == 0:
                albedo_profile.append((u_km, albedo))

            if g > 0.05:
                r_col = int(28 + albedo * 238)
                g_col = int(32 + albedo * 230)
                b_col = int(38 + albedo * 212)
            else:
                sh = ridge + crater_shade
                r_bas = 24 + (sh + 0.5) * 28
                g_bas = 28 + (sh + 0.5) * 30
                b_bas = 36 + (sh + 0.5) * 34
                r_out = 104 + (sh + 0.5) * 65
                g_out = 80 + (sh + 0.5) * 46
                b_out = 58 + (sh + 0.5) * 34
                r_col = int(r_bas * basin + r_out * (1 - basin))
                g_col = int(g_bas * basin + g_out * (1 - basin))
                b_col = int(b_bas * basin + b_out * (1 - basin))

            idx = x * 4
            row[idx] = max(0, min(255, r_col))
            row[idx + 1] = max(0, min(255, g_col))
            row[idx + 2] = max(0, min(255, b_col))
            row[idx + 3] = 255
        rows.append(row)

    return encode_png_rgba(width, height, rows), albedo_profile, span_x, span_y


# =============================================================================
# 3. PLACAS DAS VARREDURAS I, II E III (ATO III) — vírgula decimal PT-BR!
# =============================================================================
def svg_scan_plate(scan_idx):
    w, h = 1490, 565
    cx, cy = 296, 282
    img_sz = 474

    if scan_idx == 0:
        uri = render_alba_disk_png(280, pixel_block=9, coronal_noise=0.58, show_glyph_strength=0.0, night_glow=False, seed=101)
        badge_col = GOLD
        reticle_extra = ""
    elif scan_idx == 1:
        uri = render_alba_disk_png(320, pixel_block=4, coronal_noise=0.22, show_glyph_strength=0.45, night_glow=True, seed=202)
        badge_col = GOLD_PALE
        ax = cx + (-0.34 * 0.95) * (img_sz * 0.445)
        ay = cy + (-0.21) * (img_sz * 0.445)
        nx_c = cx + 0.72 * (img_sz * 0.445)
        ny_c = cy + 0.36 * (img_sz * 0.445)
        reticle_extra = f'''
          <circle cx="{ax:.1f}" cy="{ay:.1f}" r="30" fill="none" stroke="{VERMILION}" stroke-width="2.5" stroke-dasharray="6 4"/>
          <line x1="{ax+22:.1f}" y1="{ay-22:.1f}" x2="{cx+280}" y2="112" stroke="{VERMILION}" stroke-width="2"/>
          <text x="{cx+290}" y="119" fill="{VERMILION}" font-family="IBM Plex Mono" font-weight="700" font-size="25">ANOMALIA DE ALBEDO?</text>
          <circle cx="{nx_c:.1f}" cy="{ny_c:.1f}" r="18" fill="none" stroke="{GOLD_PALE}" stroke-width="2" stroke-dasharray="4 4"/>
          <line x1="{nx_c+10:.1f}" y1="{ny_c+16:.1f}" x2="{cx+120}" y2="528" stroke="{GOLD_PALE}" stroke-width="1.8"/>
          <text x="{cx+112}" y="536" text-anchor="end" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-size="24">habitats costeiros noturnos</text>
        '''
    else:
        uri = render_alba_disk_png(360, pixel_block=1.6, coronal_noise=0.06, show_glyph_strength=0.95, night_glow=True, seed=303)
        badge_col = TEAL
        ax = cx + (-0.34 * 0.95) * (img_sz * 0.445)
        ay = cy + (-0.21) * (img_sz * 0.445)
        reticle_extra = f'''
          <rect x="{ax-28:.1f}" y="{ay-28:.1f}" width="56" height="56" fill="none" stroke="{TEAL}" stroke-width="2.6"/>
          <line x1="{ax-42:.1f}" y1="{ay:.1f}" x2="{ax-28:.1f}" y2="{ay:.1f}" stroke="{TEAL}" stroke-width="2.2"/>
          <line x1="{ax+28:.1f}" y1="{ay:.1f}" x2="{ax+42:.1f}" y2="{ay:.1f}" stroke="{TEAL}" stroke-width="2.2"/>
          <line x1="{ax:.1f}" y1="{ay-42:.1f}" x2="{ax:.1f}" y2="{ay-28:.1f}" stroke="{TEAL}" stroke-width="2.2"/>
          <line x1="{ax:.1f}" y1="{ay+28:.1f}" x2="{ax:.1f}" y2="{ay+42:.1f}" stroke="{TEAL}" stroke-width="2.2"/>
          <line x1="{ax+28:.1f}" y1="{ay-28:.1f}" x2="{cx+280}" y2="112" stroke="{TEAL}" stroke-width="2"/>
          <text x="{cx+290}" y="119" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="25">ESTRUTURA 640 km (ZOOM ▼)</text>
        '''

    sc = P.SCANS[scan_idx]
    tx0 = 586
    meta_rows = [
        ("DISTÂNCIA FOCAL",     f"{sc['z_au']} UA ({sc['date_label']})", badge_col),
        ("RESOLUÇÃO REAL",      f"{sc['res_km']} km / pixel", INK_IVORY),
        ("RAIO DE IMPACTO b",   f"{fmt_pt(sc['b_rsun'], 2)} R☉  (θ{ssub('E')} = {fmt_pt(sc['theta_e_arcsec'], 2)}\")", INK_SOFT),
        ("IMAGEM PROJETADA",    f"D{ssub('img')} = {fmt_pt(sc['d_img_km'], 2)} km no vácuo", INK_SOFT),
        ("LUZ EMITIDA EM ALBA", f"ano terrestre {sc['emit_year']} (atraso 38,4 al)", TEAL),
        ("ATRASO ATÉ A TERRA",  f"{fmt_pt(sc['light_days'], 2)} dias-luz · RTG {sc['rtg_w']:.0f} W", INK_MUTED),
    ]
    meta_svg = []
    my = 172
    for k, v, col in meta_rows:
        meta_svg.append(f'<text x="{tx0}" y="{my}" fill="{INK_MUTED}" font-family="Archivo" font-weight="700" font-size="24" letter-spacing="1">{k}</text>')
        meta_svg.append(f'<text x="{tx0}" y="{my+31}" fill="{col}" font-family="IBM Plex Mono" font-weight="700" font-size="26">{v}</text>')
        my += 63

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
      <rect width="{w}" height="{h}" rx="6" fill="#080D18" stroke="#223452" stroke-width="1.5"/>
      <circle cx="{cx}" cy="{cy}" r="245" fill="none" stroke="#1C2C46" stroke-width="1.5" stroke-dasharray="5 7"/>
      <line x1="{cx-258}" y1="{cy}" x2="{cx+258}" y2="{cy}" stroke="#192840" stroke-width="1.2"/>
      <line x1="{cx}" y1="{cy-258}" x2="{cx}" y2="{cy+258}" stroke="#192840" stroke-width="1.2"/>
      <image x="{cx - img_sz/2:.1f}" y="{cy - img_sz/2:.1f}" width="{img_sz}" height="{img_sz}" href="{uri}" preserveAspectRatio="xMidYMid meet"/>
      {reticle_extra}
      <text x="{tx0}" y="68" fill="{badge_col}" font-family="Archivo" font-weight="800" font-size="32" letter-spacing="2">VARREDURA {sc['id']} · {sc['z_au']} UA</text>
      <line x1="{tx0}" y1="86" x2="{w-34}" y2="86" stroke="{badge_col}" stroke-width="2" opacity="0.5"/>
      {"".join(meta_svg)}
    </svg>'''


# =============================================================================
# 4. VARREDURA IV — PLACA CARTOMÉTRICA HERO DO GLIFO DE 640 KM (2260 x 920 px)
# =============================================================================
def svg_scan4_hero_glyph():
    w, h = 2260, 920
    map_x, map_y, map_w, map_h = 34, 86, 1340, 620
    uri, profile, span_x, span_y = render_glyph_closeup_png(670, 310)

    mcx = map_x + map_w / 2.0
    mcy = map_y + map_h / 2.0

    def km_to_px(u_km, v_km):
        px = mcx + (u_km / span_x) * map_w
        py = mcy - (v_km / span_y) * map_h
        return px, py

    # Gráfico de perfil de albedo (embaixo do mapa: y = 724..890)
    gx0, gx1 = map_x + 92, map_x + map_w - 22
    gy0, gy1 = 768, 868
    prof_pts = []
    poly_pts = [f"{gx0},{gy1}"]
    for u_km, alb in profile:
        px = gx0 + ((u_km + span_x / 2.0) / span_x) * (gx1 - gx0)
        py = gy1 - (alb / 0.95) * (gy1 - gy0)
        prof_pts.append(f"{px:.1f},{py:.1f}")
        poly_pts.append(f"{px:.1f},{py:.1f}")
    poly_pts.append(f"{gx1},{gy1}")

    rx = 1412
    # Pontos exatos no glifo completo (Chave 1 aponta para AMBOS os anéis R=320 e R=262,8 km!)
    p_outer = km_to_px(226, 226)
    p_mid   = km_to_px(210, 158)
    p_arrow = km_to_px(395, 0)
    p_bars  = km_to_px(176, -198)

    # Barra de escala de 300 km sobre o mapa
    bar_300_px = (300.0 / span_x) * map_w
    bx_s, by_s = map_x + 36, map_y + map_h - 38

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
      <rect width="{w}" height="{h}" rx="8" fill="#080E1A" stroke="{TEAL_DEEP}" stroke-width="2.2"/>
      <text x="34" y="54" fill="{TEAL}" font-family="Archivo" font-weight="800" font-size="32" letter-spacing="2">VARREDURA IV · 712 UA · JAN 2138 · 11 KM/PX — PLANÍCIE DE BASALTO (12°N, 19,5°W)</text>
      <text x="{w-34}" y="54" text-anchor="end" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="700" font-size="26">ESPELHO EQ.: 22.161 KM</text>

      <!-- Mapa cartométrico completo (anel de 640 km 100% íntegro!) -->
      <rect x="{map_x-2}" y="{map_y-2}" width="{map_w+4}" height="{map_h+4}" fill="#05080F" stroke="#30486B" stroke-width="2"/>
      <image x="{map_x}" y="{map_y}" width="{map_w}" height="{map_h}" href="{uri}" preserveAspectRatio="none"/>

      <!-- Linha de transecto de albedo (v = +95 km, cortando os 3 anéis concêntricos) -->
      <line x1="{map_x}" y1="{km_to_px(0, 95)[1]:.1f}" x2="{map_x+map_w}" y2="{km_to_px(0, 95)[1]:.1f}" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="10 8" opacity="0.72"/>

      <!-- Cotagem de diâmetro 640 km no lado esquerdo do glifo -->
      <line x1="{km_to_px(-365, 320)[0]:.1f}" y1="{km_to_px(-365, 320)[1]:.1f}" x2="{km_to_px(-365, -320)[0]:.1f}" y2="{km_to_px(-365, -320)[1]:.1f}" stroke="{GOLD_PALE}" stroke-width="2"/>
      <line x1="{km_to_px(-380, 320)[0]:.1f}" y1="{km_to_px(-365, 320)[1]:.1f}" x2="{km_to_px(-350, 320)[0]:.1f}" y2="{km_to_px(-365, 320)[1]:.1f}" stroke="{GOLD_PALE}" stroke-width="2"/>
      <line x1="{km_to_px(-380, -320)[0]:.1f}" y1="{km_to_px(-365, -320)[1]:.1f}" x2="{km_to_px(-350, -320)[0]:.1f}" y2="{km_to_px(-365, -320)[1]:.1f}" stroke="{GOLD_PALE}" stroke-width="2"/>
      <rect x="{km_to_px(-540, 26)[0]:.1f}" y="{mcy - 22:.1f}" width="136" height="40" rx="4" fill="#070B13" opacity="0.88"/>
      <text x="{km_to_px(-456, 0)[0]:.1f}" y="{mcy + 7:.1f}" text-anchor="middle" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="700" font-size="25">640 km</text>

      <!-- Barra de escala em km -->
      <rect x="{bx_s-14}" y="{by_s-44}" width="{bar_300_px+28:.1f}" height="62" rx="4" fill="#070B13" opacity="0.86"/>
      <line x1="{bx_s}" y1="{by_s}" x2="{bx_s+bar_300_px:.1f}" y2="{by_s}" stroke="{INK_IVORY}" stroke-width="4"/>
      <line x1="{bx_s}" y1="{by_s-10}" x2="{bx_s}" y2="{by_s+8}" stroke="{INK_IVORY}" stroke-width="3"/>
      <line x1="{bx_s+bar_300_px/3:.1f}" y1="{by_s-7}" x2="{bx_s+bar_300_px/3:.1f}" y2="{by_s+6}" stroke="{INK_IVORY}" stroke-width="2.5"/>
      <line x1="{bx_s+2*bar_300_px/3:.1f}" y1="{by_s-7}" x2="{bx_s+2*bar_300_px/3:.1f}" y2="{by_s+6}" stroke="{INK_IVORY}" stroke-width="2.5"/>
      <line x1="{bx_s+bar_300_px:.1f}" y1="{by_s-10}" x2="{bx_s+bar_300_px:.1f}" y2="{by_s+8}" stroke="{INK_IVORY}" stroke-width="3"/>
      <text x="{bx_s+bar_300_px/2:.1f}" y="{by_s-16}" text-anchor="middle" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="24">0 — 150 — 300 km</text>

      <!-- Linhas-guia para as 3 chaves de decifração (Chave 1 liga ambos os anéis!) -->
      <circle cx="{p_outer[0]:.1f}" cy="{p_outer[1]:.1f}" r="8" fill="{GOLD}" stroke="#070B13" stroke-width="2.5"/>
      <circle cx="{p_mid[0]:.1f}" cy="{p_mid[1]:.1f}" r="7" fill="{GOLD_PALE}" stroke="#070B13" stroke-width="2.5"/>
      <polyline points="{p_outer[0]:.1f},{p_outer[1]:.1f} 1388,{p_outer[1]:.1f} 1412,175" fill="none" stroke="{GOLD}" stroke-width="2.4"/>
      <polyline points="{p_mid[0]:.1f},{p_mid[1]:.1f} 1388,{p_mid[1]:.1f} 1412,175" fill="none" stroke="{GOLD_PALE}" stroke-width="1.8" stroke-dasharray="6 4"/>

      <circle cx="{p_arrow[0]:.1f}" cy="{p_arrow[1]:.1f}" r="8" fill="{TEAL}" stroke="#070B13" stroke-width="2.5"/>
      <polyline points="{p_arrow[0]:.1f},{p_arrow[1]:.1f} 1392,{p_arrow[1]:.1f} 1412,415" fill="none" stroke="{TEAL}" stroke-width="2.4"/>

      <circle cx="{p_bars[0]:.1f}" cy="{p_bars[1]:.1f}" r="8" fill="{VERMILION}" stroke="#070B13" stroke-width="2.5"/>
      <polyline points="{p_bars[0]:.1f},{p_bars[1]:.1f} 1388,{p_bars[1]:.1f} 1412,635" fill="none" stroke="{VERMILION}" stroke-width="2.4"/>

      <!-- 3 Cartões de Decifração -->
      <rect x="{rx}" y="86" width="814" height="205" rx="6" fill="#0F182A" stroke="{GOLD_DEEP}" stroke-width="2"/>
      <text x="{rx+24}" y="128" fill="{GOLD}" font-family="Archivo" font-weight="800" font-size="27" letter-spacing="1.2">CHAVE 1 · INVARIANTE DAS LENTES (640 km)</text>
      <text x="{rx+24}" y="168" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="26">R{ssub('méd')} / R{ssub('ext')} = 262,8 / 320,0 = 0,8212</text>
      <text x="{rx+24}" y="208" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">Razão exata entre o foco mínimo de HIP 118402 (449,8 UA)</text>
      <text x="{rx+24}" y="242" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">e o foco mínimo do Sol (547,7 UA): a prova geométrica</text>
      <text x="{rx+24}" y="276" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">de que o monumento foi dirigido especificamente a nós.</text>

      <rect x="{rx}" y="314" width="814" height="205" rx="6" fill="#0F182A" stroke="{TEAL_DEEP}" stroke-width="2"/>
      <text x="{rx+24}" y="356" fill="{TEAL}" font-family="Archivo" font-weight="800" font-size="27" letter-spacing="1.2">CHAVE 2 · VETOR DO EIXO ANTISSOLAR</text>
      <text x="{rx+24}" y="396" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="26">Alinhamento eclíptico: HIP 118402 ↔ Sol</text>
      <text x="{rx+24}" y="436" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">A seta oriental aponta para o ponto focal atrás de sua</text>
      <text x="{rx+24}" y="470" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">estrela (450 UA), indicando onde um transmissor laser</text>
      <text x="{rx+24}" y="504" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">está estacionado mirando o anel de Einstein do Sol.</text>

      <rect x="{rx}" y="542" width="814" height="205" rx="6" fill="#0F182A" stroke="{VERMILION}" stroke-width="2"/>
      <text x="{rx+24}" y="584" fill="{VERMILION}" font-family="Archivo" font-weight="800" font-size="27" letter-spacing="1.2">CHAVE 3 · ESCADA BINÁRIA DE 17 BARRAS</text>
      <text x="{rx+24}" y="624" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-weight="700" font-size="26">λ = λ{ssub('HI')}(21,11 cm) / 2¹⁷ = 1.610,27 nm</text>
      <text x="{rx+24}" y="664" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">Dezessete divisões binárias da linha universal do</text>
      <text x="{rx+24}" y="698" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">hidrogênio definem o canal exato no infravermelho</text>
      <text x="{rx+24}" y="732" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="26">próximo — sem depender de metros ou segundos humanos.</text>

      <rect x="{rx}" y="768" width="814" height="122" rx="6" fill="#0B1424" stroke="#263B5C" stroke-width="1.5"/>
      <text x="{rx+24}" y="806" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="700" font-size="25">CONTRASTE ÓPTICO DO MONUMENTO: 12,3 : 1</text>
      <text x="{rx+24}" y="842" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="25">Poeira de sílica/carbonato (albedo 0,86) sobre basalto escuro</text>
      <text x="{rx+24}" y="874" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="25">(albedo 0,07): passivo, sem manutenção, legível por milênios.</text>

      <!-- Gráfico inferior esquerdo: Perfil de Albedo (legenda no cabeçalho, ZERO colisão com a curva!) -->
      <rect x="{map_x}" y="724" width="{map_w}" height="166" rx="5" fill="#0B1322" stroke="#223554" stroke-width="1.5"/>
      <text x="{map_x+20}" y="754" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="24" letter-spacing="1">PERFIL DE ALBEDO (+95 km · 6 PICOS DOS 3 ANÉIS)</text>
      <text x="{map_x+map_w-20}" y="754" text-anchor="end" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-size="24">sílica = 0,86 · basalto = 0,07</text>
      <line x1="{gx0}" y1="{gy1}" x2="{gx1}" y2="{gy1}" stroke="{RULE_LINE}" stroke-width="1.8"/>
      <text x="{gx0-12}" y="{gy1+6}" text-anchor="end" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">0,0</text>
      <text x="{gx0-12}" y="{gy0+14}" text-anchor="end" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">0,9</text>
      <polygon points="{" ".join(poly_pts)}" fill="{TEAL}" opacity="0.22"/>
      <polyline points="{" ".join(prof_pts)}" fill="none" stroke="{TEAL}" stroke-width="2.6"/>
    </svg>'''


# =============================================================================
# 5. FORMAÇÃO DAS 9 SONDAS NO PLANO FOCAL DE 712 UA — 2270 x 355 px
# =============================================================================
def svg_swarm_focal_plane():
    w, h = 2270, 355
    cx, cy = 275, 158
    r_plane = 118
    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append(f'<rect width="{w}" height="{h}" rx="8" fill="#0A1220" stroke="#233756" stroke-width="1.8"/>')

    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r_plane}" fill="#0D222D" stroke="{TEAL}" stroke-width="2.2" stroke-dasharray="8 6"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="66" fill="none" stroke="#244B5A" stroke-width="1.5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{TEAL}" opacity="0.28"/>')
    for dy in range(-84, 88, 28):
        half_x = math.sqrt(max(0, r_plane**2 - dy**2)) * 0.85
        parts.append(f'<line x1="{cx-half_x:.1f}" y1="{cy+dy}" x2="{cx+half_x:.1f}" y2="{cy+dy}" stroke="{TEAL}" stroke-width="1.2" opacity="0.32"/>')

    dead_probes = [(-98, -76), (104, -80), (-128, 18), (126, 44), (-76, 102), (82, 98), (-28, -120), (42, 116)]
    for dx, dy in dead_probes:
        parts.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="6.5" fill="#4E607D" stroke="#070B13" stroke-width="2"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{GOLD_PALE}" stroke="{VERMILION}" stroke-width="3"/>')
    parts.append(f'<text x="{cx}" y="{cy + r_plane + 44}" text-anchor="middle" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="24">D{ssub("img")} = 4,18 km (712 UA)</text>')

    tx = 478
    parts.append(f'<text x="{tx}" y="60" fill="{GOLD}" font-family="Archivo" font-weight="800" font-size="30" letter-spacing="1.4">SITUAÇÃO DO ENXAME EM JANEIRO DE 2138 (712 UA)</text>')
    parts.append(f'<text x="{tx}" y="106" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="28">Após oito anos de varredura raster contínua através do plano focal, oito das nove</text>')
    parts.append(f'<text x="{tx}" y="144" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="28">sondas esgotaram o xenônio e derivaram para fora da zona útil. Apenas <tspan fill="{GOLD_PALE}" font-weight="700">Ocular-03</tspan></text>')
    parts.append(f'<text x="{tx}" y="182" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="28">ainda tem 1,8% de propelente — o bastante para abandonar o mapeamento do disco e</text>')
    parts.append(f'<text x="{tx}" y="220" fill="{INK_SOFT}" font-family="Source Serif 4" font-size="28">cravar seu espelho de 1,2 m exatamente no eixo cáustico sintonizado em <tspan fill="{TEAL}" font-weight="700">1.610,3 nm</tspan>.</text>')

    parts.append(f'<circle cx="{tx+12}" cy="292" r="9" fill="{GOLD_PALE}" stroke="{VERMILION}" stroke-width="2.5"/>')
    parts.append(f'<text x="{tx+32}" y="301" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="700" font-size="25">OCULAR-03: ATIVA (Xe 1,8% · RTG 91 W)</text>')
    parts.append(f'<circle cx="{tx+690}" cy="292" r="7.5" fill="#4E607D"/>')
    parts.append(f'<text x="{tx+710}" y="301" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="25">OCULAR 01–02, 04–09: DERIVA PASSIVA (Xe 0%)</text>')

    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 6. A PONTE ÓPTICA DE DUAS ESTRELAS (ATO IV) — 4590 x 510 px
# =============================================================================
def svg_double_lens_bridge():
    w, h = 4590, 510
    cy = 235
    x_tx_probe = 250
    x_star_alba = 820
    x_sun = 3770
    x_rx_probe = 4340

    parts = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
    parts.append("""
    <defs>
      <radialGradient id="k2vStar" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#FFF5DF"/>
        <stop offset="50%" stop-color="#F6A654"/>
        <stop offset="88%" stop-color="#D96726"/>
        <stop offset="100%" stop-color="#7A2D0E"/>
      </radialGradient>
      <radialGradient id="g2vSun" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#FFFDF4"/>
        <stop offset="55%" stop-color="#FFE18A"/>
        <stop offset="88%" stop-color="#F4A836"/>
        <stop offset="100%" stop-color="#C86D1A"/>
      </radialGradient>
      <linearGradient id="bridgeBeam" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#3AD5C8" stop-opacity="0.95"/>
        <stop offset="50%" stop-color="#69F0E2" stop-opacity="0.55"/>
        <stop offset="100%" stop-color="#3AD5C8" stop-opacity="0.95"/>
      </linearGradient>
    </defs>
    """)
    parts.append(f'<rect width="{w}" height="{h}" rx="10" fill="#080E1A" stroke="{TEAL_DEEP}" stroke-width="2.2"/>')
    parts.append(f'<text x="42" y="54" fill="{TEAL}" font-family="Archivo" font-weight="800" font-size="32" letter-spacing="2.2">A PONTE GRAVITACIONAL DE DUAS ESTRELAS — UM CABO DE FIBRA ÓPTICA FEITO DE ESPAÇO-TEMPO</text>')
    parts.append(f'<text x="{w-42}" y="54" text-anchor="end" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="700" font-size="27">λ = λ{ssub("HI")} / 2¹⁷ = 1.610,27 nm · 1 W → 64,0 kbit/s</text>')

    for sign in (-1, 1):
        y_k = cy + sign * 88
        y_s = cy + sign * 108
        path_d = f"M {x_tx_probe} {cy} L {x_star_alba} {y_k} L {x_sun} {y_s} L {x_rx_probe} {cy}"
        parts.append(f'<path d="{path_d}" fill="none" stroke="url(#bridgeBeam)" stroke-width="4.5"/>')
        parts.append(f'<path d="{path_d}" fill="none" stroke="#FFFFFF" stroke-width="1.2" opacity="0.55"/>')

    parts.append(
        f'<polygon points="{x_star_alba},{cy-88} {x_sun},{cy-108} {x_sun},{cy+108} {x_star_alba},{cy+88}" '
        f'fill="{TEAL}" opacity="0.08"/>'
    )

    # Estrela HIP 118402
    parts.append(f'<circle cx="{x_star_alba}" cy="{cy}" r="118" fill="#D96726" opacity="0.18"/>')
    parts.append(f'<circle cx="{x_star_alba}" cy="{cy}" r="76" fill="url(#k2vStar)"/>')
    parts.append(f'<circle cx="{x_star_alba}" cy="{cy}" r="88" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-dasharray="6 5"/>')
    parts.append(f'<text x="{x_star_alba}" y="{cy + 148}" text-anchor="middle" fill="{GOLD_PALE}" font-family="Archivo" font-weight="800" font-size="28">HIP 118402 (K2V)</text>')
    parts.append(f'<text x="{x_star_alba}" y="{cy + 182}" text-anchor="middle" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="24">0,76 M☉ · z₀ = 449,8 UA</text>')
    parts.append(f'<text x="{x_star_alba}" y="{cy + 214}" text-anchor="middle" fill="{TEAL}" font-family="IBM Plex Mono" font-size="24">G{ssub("pico")} = 5,50 × 10¹⁰</text>')

    # Estrela Sol
    parts.append(f'<circle cx="{x_sun}" cy="{cy}" r="142" fill="#F4A836" opacity="0.18"/>')
    parts.append(f'<circle cx="{x_sun}" cy="{cy}" r="94" fill="url(#g2vSun)"/>')
    parts.append(f'<circle cx="{x_sun}" cy="{cy}" r="108" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-dasharray="6 5"/>')
    parts.append(f'<text x="{x_sun}" y="{cy + 148}" text-anchor="middle" fill="{GOLD}" font-family="Archivo" font-weight="800" font-size="28">SOL (G2V)</text>')
    parts.append(f'<text x="{x_sun}" y="{cy + 182}" text-anchor="middle" fill="{INK_SOFT}" font-family="IBM Plex Mono" font-size="24">1,00 M☉ · z₀ = 547,7 UA</text>')
    parts.append(f'<text x="{x_sun}" y="{cy + 214}" text-anchor="middle" fill="{TEAL}" font-family="IBM Plex Mono" font-size="24">G{ssub("pico")} = 7,24 × 10¹⁰</text>')

    # Farol transmissor de Alba (com ampla margem lateral!)
    parts.append(f'<circle cx="{x_tx_probe}" cy="{cy}" r="14" fill="{TEAL}" stroke="#FFF" stroke-width="3"/>')
    parts.append(f'<text x="{x_tx_probe}" y="{cy - 98}" text-anchor="middle" fill="{TEAL}" font-family="Archivo" font-weight="800" font-size="27">FAROL DE ALBA</text>')
    parts.append(f'<text x="{x_tx_probe}" y="{cy - 64}" text-anchor="middle" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-size="24">450 UA atrás de HIP 118402</text>')
    parts.append(f'<text x="{x_tx_probe}" y="{cy + 78}" text-anchor="middle" fill="{GOLD_PALE}" font-family="IBM Plex Mono" font-weight="700" font-size="25">Laser 1,0 W</text>')
    parts.append(f'<text x="{x_tx_probe}" y="{cy + 110}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">espelho 1,0 m</text>')

    # Receptora Ocular-03 (com ampla margem lateral!)
    parts.append(f'<circle cx="{x_rx_probe}" cy="{cy}" r="14" fill="{GOLD_PALE}" stroke="{VERMILION}" stroke-width="3"/>')
    parts.append(f'<text x="{x_rx_probe}" y="{cy - 98}" text-anchor="middle" fill="{GOLD_PALE}" font-family="Archivo" font-weight="800" font-size="27">OCULAR-03</text>')
    parts.append(f'<text x="{x_rx_probe}" y="{cy - 64}" text-anchor="middle" fill="{INK_IVORY}" font-family="IBM Plex Mono" font-size="24">712 UA atrás do Sol</text>')
    parts.append(f'<text x="{x_rx_probe}" y="{cy + 78}" text-anchor="middle" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="25">64,0 kbit/s</text>')
    parts.append(f'<text x="{x_rx_probe}" y="{cy + 110}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">espelho 1,2 m</text>')

    # Comparativo central de Orçamento de Enlace (com extrapolação explícita na prancha!)
    bx, by, bw = 1140, 102, 2310
    parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="328" rx="8" fill="#0A1424" stroke="#26405E" stroke-width="1.8" opacity="0.96"/>')
    parts.append(f'<text x="{bx + bw/2:.1f}" y="{by + 40}" text-anchor="middle" fill="{INK_IVORY}" font-family="Archivo" font-weight="800" font-size="28" letter-spacing="1.4">ORÇAMENTO DE ENLACE A 38,4 ANOS-LUZ (LASER 1 W · ESPELHOS 1,0 m → 1,2 m · λ = 1.610,3 nm)</text>')
    parts.append(f'<text x="{bx + bw/2:.1f}" y="{by + 74}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">Extrapolação explícita: ganho efetivo coronal K2V G{ssub("ef,tx")} = 10⁴ × ganho médio solar G{ssub("méd,rx")} = 8,42×10⁸ × eficiência óptica η = 0,25</text>')

    rows_lb = [
        ("Sem lente gravitacional",      "5,3 × 10⁻⁶ fótons/s", "1 fóton a cada 52,8 horas — silêncio absoluto", 24,  "#556682", INK_MUTED),
        ("Apenas a lente do Sol",        "4.427 fótons/s",      "soterrado pelo ruído de fundo da coroa solar",  470, GOLD_DEEP, GOLD_PALE),
        ("PONTE DE LENTE DUPLA (ATIVA)", "4,43 × 10⁷ fótons/s", "5,46 pW recebidos → 64,0 kbit/s (13,54 GB em 19d 14h)", 1660, TEAL, TEAL),
    ]
    ry = by + 104
    for lbl, val, note, bar_w, bcol, tcol in rows_lb:
        parts.append(f'<text x="{bx + 28}" y="{ry + 36}" fill="{INK_IVORY}" font-family="Archivo" font-weight="700" font-size="26">{lbl}</text>')
        bar_x0 = bx + 520
        parts.append(f'<rect x="{bar_x0}" y="{ry + 8}" width="1755" height="44" rx="4" fill="#101C30"/>')
        parts.append(f'<rect x="{bar_x0}" y="{ry + 8}" width="{bar_w}" height="44" rx="4" fill="{bcol}"/>')
        if bar_w > 900:
            parts.append(f'<text x="{bar_x0 + 20}" y="{ry + 38}" fill="#051318" font-family="IBM Plex Mono" font-weight="700" font-size="25">{val}  —  {note}</text>')
        else:
            parts.append(f'<text x="{bar_x0 + bar_w + 18}" y="{ry + 38}" fill="{tcol}" font-family="IBM Plex Mono" font-weight="600" font-size="25">{val}  ·  {note}</text>')
        ry += 66

    parts.append('</svg>')
    return "\n".join(parts)


# =============================================================================
# 7. CURVA DE VIDA DA MISSÃO (2098–2142): RTG, XENÔNIO & TRAVA DE 19 DIAS — 2380 x 565 px
# =============================================================================
def svg_mission_life_chart():
    w, h = 2380, 565
    x0, x1 = 148, 2245
    y0, y1 = 88, 455
    yr_min, yr_max = 2098.0, 2142.0

    def tx(yr):
        return x0 + (yr - yr_min) / (yr_max - yr_min) * (x1 - x0)

    def py_rtg(watts):
        return y1 - (watts / 250.0) * (y1 - y0)

    def py_xe(pct):
        return y1 - (pct / 100.0) * (y1 - y0)

    rtg_pts = []
    for i in range(180):
        yr = yr_min + (yr_max - yr_min) * i / 179.0
        rtg_pts.append(f"{tx(yr):.1f},{py_rtg(P.rtg_power(yr)):.1f}")

    xe_knots = [
        (2098.0, 100.0), (2102.2, 98.0), (2129.5, 96.0),
        (2130.6, 74.0), (2132.9, 50.0), (2135.5, 24.0),
        (2137.98, 1.8), (2138.06, 0.0), (2142.0, 0.0),
    ]
    xe_pts = [f"{tx(y):.1f},{py_xe(p):.1f}" for y, p in xe_knots]

    grid = []
    for yr in range(2100, 2145, 5):
        xx = tx(yr)
        grid.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" stroke="{GRID_LINE}" stroke-width="1.3" stroke-dasharray="4 6"/>')
        grid.append(f'<text x="{xx:.1f}" y="{y1 + 36}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="25">{yr}</text>')
    for pw in [50, 100, 150, 200]:
        yy = py_rtg(pw)
        grid.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID_LINE}" stroke-width="1.2"/>')
        grid.append(f'<text x="{x0 - 16}" y="{yy + 9:.1f}" text-anchor="end" fill="{GOLD}" font-family="IBM Plex Mono" font-size="25">{pw} W</text>')
    for pct in [0, 25, 50, 75, 100]:
        yy = py_xe(pct)
        grid.append(f'<text x="{x1 + 16}" y="{yy + 9:.1f}" text-anchor="start" fill="{TEAL}" font-family="IBM Plex Mono" font-size="25">{pct}%</text>')

    x_arr = tx(2129.9)
    x_end = tx(2138.06)

    # Caixa de chamada do fim da trava posicionada no espaço livre à esquerda (x = 760..1360),
    # com linha tracejada horizontal apontando direto ao ponto vermelho em (x_end, y1) — ZERO cruzamento!
    cb_x, cb_y, cb_w, cb_h = 740, 294, 610, 126

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">
      <rect width="{w}" height="{h}" rx="8" fill="#0A111E" stroke="#223452" stroke-width="1.8"/>
      <text x="36" y="52" fill="{INK_IVORY}" font-family="Archivo" font-weight="800" font-size="30" letter-spacing="1.4">CURVA DE VIDA DE OCULAR-03 (2098–2142): POTÊNCIA DO RTG Pu-238 &amp; RESERVA DE XENÔNIO</text>
      {"".join(grid)}
      <rect x="{x_arr:.1f}" y="{y0}" width="{x_end - x_arr:.1f}" height="{y1 - y0}" fill="{TEAL}" opacity="0.09"/>
      <text x="{(x_arr + x_end)/2:.1f}" y="{y0 + 32}" text-anchor="middle" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="24">ZONA FOCAL (550–712 UA)</text>

      <rect x="{x_end - 18:.1f}" y="{y0}" width="24" height="{y1 - y0}" fill="{VERMILION}" opacity="0.34"/>
      <line x1="{x_end:.1f}" y1="{y0}" x2="{x_end:.1f}" y2="{y1}" stroke="{VERMILION}" stroke-width="3.2"/>

      <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2.2"/>
      <line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{RULE_LINE}" stroke-width="2.2"/>

      <polyline points="{" ".join(xe_pts)}" fill="none" stroke="{TEAL}" stroke-width="4"/>
      <polyline points="{" ".join(rtg_pts)}" fill="none" stroke="{GOLD}" stroke-width="4.2"/>

      <text x="{tx(2112):.1f}" y="{py_rtg(174) - 18:.1f}" fill="{GOLD}" font-family="IBM Plex Mono" font-weight="700" font-size="26">RTG Pu-238 (220 W → 91 W em 40 anos)</text>
      <text x="{tx(2112):.1f}" y="{py_xe(96) + 36:.1f}" fill="{TEAL}" font-family="IBM Plex Mono" font-weight="700" font-size="26">Propelente Xe de estação (34 kg = 100%)</text>

      <!-- Chamada limpa no quadrante livre inferior-esquerdo + seta para o fim do Xe -->
      <polyline points="{cb_x + cb_w},{cb_y + 72} {x_end - 22:.1f},{cb_y + 72} {x_end - 8:.1f},{y1 - 8:.1f}" fill="none" stroke="{VERMILION}" stroke-width="2.2" stroke-dasharray="6 5"/>
      <circle cx="{x_end:.1f}" cy="{py_rtg(91.0):.1f}" r="8" fill="{GOLD_PALE}"/>
      <circle cx="{x_end:.1f}" cy="{py_xe(0.0):.1f}" r="9" fill="{VERMILION}" stroke="#FFF" stroke-width="2.5"/>
      <rect x="{cb_x}" y="{cb_y}" width="{cb_w}" height="{cb_h}" rx="6" fill="#1C1216" stroke="{VERMILION}" stroke-width="2"/>
      <text x="{cb_x + 24}" y="{cb_y + 38}" fill="{VERMILION}" font-family="IBM Plex Mono" font-weight="700" font-size="25">23 JAN 2138 · 712,4 UA · Xe = 0%</text>
      <text x="{cb_x + 24}" y="{cb_y + 74}" fill="{INK_IVORY}" font-family="Archivo" font-weight="600" font-size="25">Trava de 19d 14h (470 h): 13,54 GB</text>
      <text x="{cb_x + 24}" y="{cb_y + 106}" fill="{INK_SOFT}" font-family="Archivo" font-size="24">RTG ainda produz 91 W, mas sem Xe a sonda deriva.</text>

      <text x="38" y="{(y0+y1)/2:.1f}" text-anchor="middle" fill="{GOLD}" font-family="Archivo" font-weight="700" font-size="25" transform="rotate(-90 38 {(y0+y1)/2:.1f})">POTÊNCIA RTG (W)</text>
      <text x="{w-30}" y="{(y0+y1)/2:.1f}" text-anchor="middle" fill="{TEAL}" font-family="Archivo" font-weight="700" font-size="25" transform="rotate(90 {w-30} {(y0+y1)/2:.1f})">XENÔNIO (%)</text>
      <text x="{(x0+x1)/2:.1f}" y="{h - 22}" text-anchor="middle" fill="{INK_MUTED}" font-family="IBM Plex Mono" font-size="24">Lançamento 2098 · Periélio 2102 · Chegada 550 UA 2129 · Varreduras I–IV 2130–2138 · Deriva interestelar perpétua</text>
    </svg>'''
