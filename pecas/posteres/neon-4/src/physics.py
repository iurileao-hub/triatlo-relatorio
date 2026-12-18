#!/usr/bin/env python3
"""
Fonte única de verdade física para o infográfico 'O OLHO DE 550 UA'.
Todas as grandezas são derivadas de constantes fundamentais (CODATA/IAU)
e exportadas como dicionário para o gerador do pôster.
"""

import math

# =============================================================================
# 1. CONSTANTES FUNDAMENTAIS (SI)
# =============================================================================
C = 299_792_458.0              # m/s
G = 6.67430e-11                # m^3 kg^-1 s^-2
H_PLANCK = 6.62607015e-34      # J s
SIGMA_SB = 5.670374419e-8      # W m^-2 K^-4
AU = 149_597_870_700.0         # m
LY = 9.4607304725808e15        # m
PC = 3.0856775814913673e16     # m
YEAR_S = 365.25 * 86400.0      # s
DAY_S = 86400.0                # s
G0 = 9.80665                   # m/s^2

# Sol
M_SUN = 1.98847e30             # kg
MU_SUN = G * M_SUN             # m^3/s^2
R_SUN = 6.957e8                # m
L_SUN = 3.828e26               # W
R_S_SUN = 2 * G * M_SUN / C**2 # 2953.34 m

# Terra
R_EARTH = 6.371e6              # m
M_EARTH = 5.9722e24            # kg
S_EARTH = L_SUN / (4 * math.pi * AU**2)  # 1361.2 W/m^2

# Linha hiperfina do hidrogênio (21 cm)
FREQ_HI = 1_420_405_751.768    # Hz
LAMBDA_HI = C / FREQ_HI        # 0.21106114 m

# =============================================================================
# 2. SISTEMA ALVO: HIP 118402 (K2V) & PLANETA ALBA (HIP 118402 c)
# =============================================================================
D_LY = 38.4
D_M = D_LY * LY
D_PC = D_M / PC

M_STAR = 0.76 * M_SUN
R_STAR = 0.79 * R_SUN
L_STAR = 0.34 * L_SUN
T_STAR = (L_STAR / (4 * math.pi * R_STAR**2 * SIGMA_SB))**0.25  # 4959 K
R_S_STAR = 2 * G * M_STAR / C**2                                # 2244.54 m

A_ALBA_AU = 0.58
A_ALBA_M = A_ALBA_AU * AU
FLUX_ALBA = L_STAR / (4 * math.pi * A_ALBA_M**2)                # 1376 W/m^2
FLUX_RATIO = FLUX_ALBA / S_EARTH                                # 1.011
P_ALBA_S = 2 * math.pi * math.sqrt(A_ALBA_M**3 / (G * M_STAR))
P_ALBA_DAYS = P_ALBA_S / DAY_S                                  # 185.1 d
V_ORB_ALBA = 2 * math.pi * A_ALBA_M / P_ALBA_S                  # 34.10 km/s

R_ALBA = 1.12 * R_EARTH                                         # 7135.5 km
D_ALBA = 2 * R_ALBA                                             # 14271 km
M_ALBA = 1.38 * M_EARTH
G_ALBA = G * M_ALBA / R_ALBA**2                                 # 10.80 m/s^2 (1.10 g)
RHO_ALBA = M_ALBA / ((4/3) * math.pi * R_ALBA**3)               # 5416 kg/m^3
T_EQ_ALBA = ((FLUX_ALBA * (1 - 0.29)) / (4 * SIGMA_SB))**0.25   # 256.2 K
ROT_ALBA_H = 27.4

# =============================================================================
# 3. LENTE GRAVITACIONAL SOLAR & ESTRELA-ALVO
# =============================================================================
Z0_SUN_M = R_SUN**2 / (2 * R_S_SUN)
Z0_SUN_AU = Z0_SUN_M / AU                                       # 547.74 UA
Z0_STAR_M = R_STAR**2 / (2 * R_S_STAR)
Z0_STAR_AU = Z0_STAR_M / AU                                     # 449.80 UA
ALPHA_SUN_ARCSEC = math.degrees(2 * R_S_SUN / R_SUN) * 3600.0   # 1.751"

def sgl_params(z_au, lam_m=550e-9, d_tel=1.2):
    z = z_au * AU
    b = math.sqrt(2 * R_S_SUN * z)
    b_rsun = b / R_SUN
    theta_e_rad = b / z
    theta_e_arcsec = math.degrees(theta_e_rad) * 3600.0
    gain_peak = 4 * math.pi**2 * R_S_SUN / lam_m
    gain_avg = (4 * b) / (math.pi * d_tel)
    d_img_m = D_ALBA * (z / D_M)
    light_days = z / (C * DAY_S)
    return {
        "z_au": z_au,
        "b_m": b,
        "b_rsun": b_rsun,
        "theta_e_arcsec": theta_e_arcsec,
        "gain_peak": gain_peak,
        "gain_avg": gain_avg,
        "d_img_km": d_img_m / 1000.0,
        "light_days": light_days,
    }

# =============================================================================
# 4. ASTRODINÂMICA SUNDIVER (VELA DE CARBONO + OBERTH)
# =============================================================================
R_PERI = 4.5 * R_SUN                # 3.13 milhões km
R_JUP = 5.2 * AU
A_FALL = 0.5 * (R_PERI + R_JUP)
T_FALL_YR = 0.5 * math.sqrt((A_FALL / AU)**3)  # 2.11 anos

V_PERI_IN = math.sqrt(MU_SUN * (2 / R_PERI - 1 / A_FALL))       # 290.59 km/s
V_ESC_PERI = math.sqrt(2 * MU_SUN / R_PERI)                     # 291.18 km/s

ISP = 310.0
MASS_RATIO_STAGE = 3.10
DV_OBERTH = ISP * G0 * math.log(MASS_RATIO_STAGE)               # 3.44 km/s
V_AFTER_BURN = V_PERI_IN + DV_OBERTH                            # 294.03 km/s

M_PROBE_WITH_SAIL = 240.0           # kg (180 kg sonda + 60 kg vela/hastes)
AREA_SAIL = 14_400.0                # m^2 (120 x 120 m)
REFL_SAIL = 0.85
SIGMA_LOAD = (M_PROBE_WITH_SAIL * 1000.0) / AREA_SAIL           # 16.67 g/m^2
SIGMA_CRIT = (L_SUN * (1 + REFL_SAIL) / (4 * math.pi * C * MU_SUN)) * 1000.0
BETA_SAIL = SIGMA_CRIT / SIGMA_LOAD                             # 0.0850

R_JETT = 5.0 * AU
V_AT_JETT_SQ = V_AFTER_BURN**2 - 2 * (1 - BETA_SAIL) * MU_SUN * (1/R_PERI - 1/R_JETT)
V_INF = math.sqrt(V_AT_JETT_SQ - 2 * MU_SUN / R_JETT)           # 94.05 km/s
V_INF_AU_YR = V_INF * YEAR_S / AU                               # 19.84 UA/ano

FLUX_PERI = L_SUN / (4 * math.pi * R_PERI**2)                   # 3.11 MW/m^2
T_SAIL = ((0.15 * FLUX_PERI) / (2 * 0.55 * SIGMA_SB))**0.25     # 1653 K
T_SHIELD = ((0.80 * FLUX_PERI) / ((0.90 + 0.15) * SIGMA_SB))**0.25  # 2542 K

def cruise_time_sundiver(z_au):
    r_end = z_au * AU
    n = 40_000
    ln0, ln1 = math.log(R_PERI), math.log(r_end)
    dlr = (ln1 - ln0) / n
    t_s = 0.0
    for i in range(n):
        r = math.exp(ln0 + (i + 0.5) * dlr)
        if r <= R_JETT:
            v_sq = V_AFTER_BURN**2 - 2 * (1 - BETA_SAIL) * MU_SUN * (1/R_PERI - 1/r)
        else:
            v_sq = V_INF**2 + 2 * MU_SUN / r
        t_s += (r * dlr) / math.sqrt(v_sq)
    return t_s / YEAR_S

def velocity_at_r(r_m):
    if r_m <= R_JETT:
        v_sq = V_AFTER_BURN**2 - 2 * (1 - BETA_SAIL) * MU_SUN * (1/R_PERI - 1/r_m)
    else:
        v_sq = V_INF**2 + 2 * MU_SUN / r_m
    return math.sqrt(v_sq)

# =============================================================================
# 5. PONTE ÓPTICA DE LENTE DUPLA (λ = λ_HI / 2^17 = 1610.3 nm)
# =============================================================================
LAMBDA_BRIDGE = LAMBDA_HI / (2**17)                             # 1610.27 nm
GAIN_PEAK_SUN_B = 4 * math.pi**2 * R_S_SUN / LAMBDA_BRIDGE      # 7.24e10
GAIN_PEAK_STAR_B = 4 * math.pi**2 * R_S_STAR / LAMBDA_BRIDGE    # 5.50e10

# Transmissor compacto de longa duração em 450 UA atrás de HIP 118402:
# Laser contínuo de 1.0 W, espelho D_tx = 1.0 m, recebido pela Ocular (D_rx = 1.2 m) em 712 UA.
P_TX = 1.0        # W
D_TX = 1.0        # m
D_RX = 1.2        # m
B_TX = math.sqrt(2 * R_S_STAR * 450.0 * AU)
B_RX = math.sqrt(2 * R_S_SUN * 712.0 * AU)

FRIIS_0 = (math.pi * D_TX * D_RX / (4 * LAMBDA_BRIDGE * D_M))**2
G_RX_LENS = (4 * B_RX) / (math.pi * D_RX)                       # 8.42e8 (amplificação média sobre 1.2 m)
# Em transmissão através da coroa K2V + desalinhamento residual da cáustica (~15 m) + cintilação:
# Ganho efetivo do transmissor estelar: G_tx_eff = 1.0e4 (conservador, 10^5x abaixo do limite ideal de vácuo)
G_TX_EFF = 1.0e4
ETA_OPT = 0.25
E_PHOTON = H_PLANCK * C / LAMBDA_BRIDGE

P_RX_NOLENS = P_TX * ETA_OPT * FRIIS_0
PH_NOLENS = P_RX_NOLENS / E_PHOTON                              # 5.25e-6 fótons/s (1 fóton a cada 53 horas!)

P_RX_SINGLE = P_RX_NOLENS * G_RX_LENS
PH_SINGLE = P_RX_SINGLE / E_PHOTON                              # 4427 fótons/s (soterrado pelo ruído coronal)

P_RX_DOUBLE = P_RX_NOLENS * G_TX_EFF * G_RX_LENS                # 5.47e-12 W
PH_DOUBLE = P_RX_DOUBLE / E_PHOTON                              # 4.43e7 fótons/s!

# Ruído de fundo da coroa solar no Anel de Einstein em b = 1.14 R_sun, filtro ultraestreito Δλ = 0.02 nm:
# Brilho coronal K+F em 1.14 R_sun ≈ 1.8e-6 * B_sun. Em 1610 nm, fluxo espectral solar a 1 UA ≈ 0.24 W/(m²·nm).
# Na distância 712 UA, fluxo solar total ~ 0.24 / 712^2 = 4.73e-7 W/(m²·nm).
# Fração coronal no anel (largura resolvida pelo telescópio 1.2 m): ~ 2.2e-7 do disco solar ->
# Potência coronal no filtro de 0.02 nm sobre área 1.13 m² ≈ 2.4e-15 W (~1.9e4 fótons/s -> SNR excelente!).
# Limitada pela largura de banda do modulador PPM-16 do receptor de baixa potência (91 We) + codificação FEC:
# Taxa de dados efetiva decodificada (limitada por SNR coronal e eletrônica de bordo): 64.0 kbit/s!
# Em 19 dias e 14 horas (470 h = 1.692.000 s):
BITRATE_KBPS = 64.0
LOCK_HOURS = 19 * 24 + 14  # 470 h
TOTAL_BYTES = (BITRATE_KBPS * 1000.0 / 8.0) * (LOCK_HOURS * 3600.0)
TOTAL_GB = TOTAL_BYTES / 1e9  # 13.536 GB!

# =============================================================================
# 6. DECAIMENTO DO RTG Pu-238 (Início 2098: 220 We)
# =============================================================================
T_HALF_PU238 = 87.7
def rtg_power(yr, yr0=2098.0, p0=220.0, deg=0.014):
    dt = yr - yr0
    return p0 * (0.5**(dt / T_HALF_PU238)) * ((1.0 - deg)**dt)

# =============================================================================
# 7. RESUMO DAS 4 VARREDURAS
# =============================================================================
SCANS = [
    {"id": "I",   "z_au": 565, "res_km": 140, "date_label": "AGO 2130", "year": 2130.6, "emit_year": "2092"},
    {"id": "II",  "z_au": 610, "res_km": 48,  "date_label": "NOV 2132", "year": 2132.9, "emit_year": "2094"},
    {"id": "III", "z_au": 662, "res_km": 18,  "date_label": "JUN 2135", "year": 2135.5, "emit_year": "2097"},
    {"id": "IV",  "z_au": 712, "res_km": 11,  "date_label": "JAN 2138", "year": 2138.0, "emit_year": "2099"},
]
for s in SCANS:
    p = sgl_params(s["z_au"], 550e-9, 1.2)
    s.update(p)
    s["rtg_w"] = rtg_power(s["year"])
    s["d_eq_km"] = (1.22 * 550e-9 * D_M / (s["res_km"] * 1000.0)) / 1000.0

if __name__ == "__main__":
    print(f"Sol: z0 = {Z0_SUN_AU:.2f} UA | r_s = {R_S_SUN:.1f} m | α = {ALPHA_SUN_ARCSEC:.3f}\"")
    print(f"HIP 118402: z0 = {Z0_STAR_AU:.2f} UA | r_s = {R_S_STAR:.1f} m | Teff = {T_STAR:.0f} K")
    print(f"Alba: d={D_LY} al, D={D_ALBA/1000:.0f} km, P={P_ALBA_DAYS:.1f} d, S={FLUX_ALBA:.0f} W/m² ({FLUX_RATIO:.2f} S⊕)")
    print(f"Sundiver: v_inf={V_INF/1000:.2f} km/s ({V_INF_AU_YR:.2f} UA/ano), T_escudo={T_SHIELD:.0f} K, T_vela={T_SAIL:.0f} K")
    print(f"Ponte 1610.3 nm (1 W, 1 m -> 1.2 m):")
    print(f"  Sem lente:   {PH_NOLENS:.2e} fótons/s (1 fóton a cada {1/(PH_NOLENS*3600):.1f} h)")
    print(f"  Só Sol:      {PH_SINGLE:,.0f} fótons/s")
    print(f"  Ponte dupla: {PH_DOUBLE:.2e} fótons/s ({P_RX_DOUBLE:.2e} W) -> {BITRATE_KBPS:.1f} kbit/s -> {TOTAL_GB:.2f} GB em 19d 14h")
    for s in SCANS:
        print(f"  Varredura {s['id']:3s} ({s['date_label']}): {s['z_au']} UA | b={s['b_rsun']:.2f} R☉ | "
              f"θ_E={s['theta_e_arcsec']:.2f}\" | D_img={s['d_img_km']:.2f} km | "
              f"{s['res_km']:3d} km/px (espelho eq. {s['d_eq_km']:,.0f} km) | RTG {s['rtg_w']:.0f} W | atraso {s['light_days']:.2f} d-luz")
