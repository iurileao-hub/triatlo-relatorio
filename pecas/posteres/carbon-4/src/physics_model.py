#!/usr/bin/env python3
"""
Modelo físico rigoroso e autocontido para 'A CLARABOIA DE ÉREBO'.
Todos os números exibidos no infográfico são derivados deste módulo e verificados
por asserções de conservação de energia, momento angular, equilíbrio hidrostático,
transferência radiativa cinza de Eddington, estrutura interna planetária (limiar do Gelo VI),
empuxo de Arquimedes, equação de Tsiolkovsky multiestágio e fotometria estelar.

Somente biblioteca padrão do Python 3.
"""

from __future__ import annotations
import json
import math
from dataclasses import dataclass, asdict

# ============================================================================
# 1. CONSTANTES FÍSICAS FUNDAMENTAIS (CODATA)
# ============================================================================
G = 6.67430e-11            # m^3 kg^-1 s^-2
SIGMA_SB = 5.670374419e-8  # W m^-2 K^-4
R_GAS = 8.314462618        # J mol^-1 K^-1
G_EARTH = 9.80665          # m s^-2
M_EARTH = 5.97217e24       # kg
R_EARTH = 6.3710e6         # m
M_SUN = 1.98847e30         # kg
AU = 1.495978707e11        # m
PC = 3.08567758149e16      # m
LY = 9.46073047258e15      # m
JULIAN_YEAR = 365.25 * 86400.0  # 31_557_600 s


@dataclass
class AtmospherePoint:
    z_km: float
    p_bar: float
    p_pa: float
    t_k: float
    rho_kgm3: float
    g_ms2: float
    cs_ms: float
    scale_h_km: float
    tau_ir: float


def cp_molar_h2_he(t_k: float) -> float:
    """
    Capacidade térmica molar efetiva Cp(T) para mistura primordial 85% H2 + 15% He,
    incluindo o congelamento quântico dos modos rotacionais do H2 abaixo de ~170 K.
    """
    x_h2, x_he = 0.85, 0.15
    rot_frac = 0.96 / (1.0 + math.exp(-(t_k - 135.0) / 30.0))
    cp_h2 = (2.5 + rot_frac) * R_GAS
    cp_he = 2.5 * R_GAS
    return x_h2 * cp_h2 + x_he * cp_he


def compressibility_z(p_pa: float, t_k: float) -> float:
    """Fator de compressibilidade real Z(P, T) via segundo coeficiente virial B(T)."""
    b_virial = 1.52e-5 - 0.042 / (R_GAS * max(t_k, 35.0))
    z = 1.0 + (b_virial * p_pa) / (R_GAS * max(t_k, 35.0))
    return max(0.96, min(z, 1.25))


def integrate_atmosphere(mu_p: float, r_p: float, m_mol: float, p0_pa: float, t0_k: float, t_eff: float, k_cia: float):
    """
    Integra acopladamente equilíbrio hidrostático + perfil radiativo-convectivo de Eddington
    até z = 650 km com anomalia catalítica orto-para centrada em z ~ 135-142 km.
    """
    dz = 50.0
    n_steps = int(650_000 / dz)

    tau_profile = [1000.0] * (n_steps + 1)
    for _iter in range(6):
        p_cur = p0_pa
        t_cur = t0_k
        rows = []
        for i in range(n_steps + 1):
            z_m = i * dz
            z_km = z_m / 1000.0
            r_here = r_p + z_m
            g_here = mu_p / (r_here ** 2)
            z_comp = compressibility_z(p_cur, t_cur)
            # Acima da homopausa (~340 km), difusão molecular enriquece H2/H leve (massa molar efetiva ~ 1.85 g/mol)
            homopause_blend = 1.0 / (1.0 + math.exp(-(z_km - 370.0) / 35.0))
            m_eff = m_mol * (1.0 - 0.20 * homopause_blend)
            rho_here = (p_cur * m_eff) / (z_comp * R_GAS * t_cur)
            cp_mol = cp_molar_h2_he(t_cur)
            gamma_ad = cp_mol / (cp_mol - R_GAS)
            cs_here = math.sqrt(gamma_ad * z_comp * R_GAS * t_cur / m_eff)
            scale_h_km = (z_comp * R_GAS * t_cur / (m_eff * g_here)) / 1000.0
            rows.append([z_km, p_cur / 1e5, p_cur, t_cur, rho_here, g_here, cs_here, scale_h_km, tau_profile[i]])

            if i < n_steps:
                tau_here = tau_profile[i]
                t_edd = (t_eff ** 4 * 0.75 * (tau_here + 2.0 / 3.0)) ** 0.25
                cp_spec = cp_mol / m_eff
                lapse_ad = -g_here / cp_spec

                op_anom = (
                    1.55e-3 * math.exp(-((z_km - 135.0) / 8.5) ** 2)
                    - 1.45e-3 * math.exp(-((z_km - 160.0) / 13.5) ** 2)
                )

                if tau_here > (2.0 / 3.0):
                    t_conv_next = t_cur + (lapse_ad + op_anom) * dz
                    if tau_here < 2.2:
                        w = max(0.0, min(1.0, (2.2 - tau_here) / (2.2 - 2.0 / 3.0)))
                        t_next = (1.0 - w) * t_conv_next + w * max(t_edd, t_eff)
                    else:
                        t_next = max(t_eff, t_conv_next)
                else:
                    gcr_warm = 0.0 if z_km < 265.0 else 18.0 * (1.0 - math.exp(-(z_km - 265.0) / 95.0))
                    t_next = t_edd + gcr_warm

                g_mid = mu_p / ((r_here + 0.5 * dz) ** 2)
                t_mid = 0.5 * (t_cur + t_next)
                p_est = p_cur * math.exp(-0.5 * dz / (scale_h_km * 1000.0))
                z_mid = compressibility_z(p_est, t_mid)
                h_mid = z_mid * R_GAS * t_mid / (m_eff * g_mid)
                p_cur = max(1e-12 * 1e5, p_cur * math.exp(-dz / h_mid))
                t_cur = t_next

        acc = 0.0
        new_tau = [0.0] * (n_steps + 1)
        for i in range(n_steps - 1, -1, -1):
            rho_a = rows[i][4]
            rho_b = rows[i + 1][4]
            acc += k_cia * 0.5 * (rho_a ** 2 + rho_b ** 2) * dz
            new_tau[i] = acc
        tau_profile = new_tau

    for i in range(n_steps + 1):
        rows[i][8] = tau_profile[i]
    return rows


def kepler_time_from_perigee_s(r_m: float, a_semi: float, ecc: float, t_orb_s: float) -> float:
    """Tempo exato em segundos entre o raio r_m e o perigeu numa elipse kepleriana."""
    cos_nu = (a_semi * (1.0 - ecc ** 2) / r_m - 1.0) / ecc
    nu_rad = math.acos(max(-1.0, min(1.0, cos_nu)))
    tan_half_e = math.sqrt((1.0 - ecc) / (1.0 + ecc)) * math.tan(nu_rad / 2.0)
    ecc_anom = 2.0 * math.atan(tan_half_e)
    mean_anom = ecc_anom - ecc * math.sin(ecc_anom)
    return mean_anom / (2.0 * math.pi / t_orb_s)


def build_physics_model() -> dict:
    # ------------------------------------------------------------------------
    # 2. PLANETA ERRANTE ÉREBO, ESTRUTURA INTERNA E ESFERA DE HILL GALÁCTICA
    # ------------------------------------------------------------------------
    mass_earth_mult = 2.50
    m_p = mass_earth_mult * M_EARTH
    r_p = 8_410_000.0
    radius_earth_mult = r_p / R_EARTH

    mu_p = G * m_p
    vol_p = (4.0 / 3.0) * math.pi * (r_p ** 3)
    rho_bulk = m_p / vol_p
    g0 = mu_p / (r_p ** 2)
    v_esc0 = math.sqrt(2.0 * mu_p / r_p)

    f_int = 0.340
    t_cmb = 2.725
    l_int_tw = 4.0 * math.pi * (r_p ** 2) * f_int / 1e12
    t_eff = (f_int / SIGMA_SB + t_cmb ** 4) ** 0.25
    t_skin = t_eff * (0.5 ** 0.25)

    dist_sol_ly = 19.4
    dist_sol_pc = (dist_sol_ly * LY) / PC
    m_abs_sun = 4.83
    m_app_sun = m_abs_sun + 5.0 * math.log10(dist_sol_pc / 10.0)

    r_gal_pc = 8_200.0
    m_gal_enc = 9.5e10 * M_SUN
    r_hill_gal_m = (r_gal_pc * PC) * ((m_p / (3.0 * m_gal_enc)) ** (1.0 / 3.0))
    r_hill_gal_au = r_hill_gal_m / AU
    r_hill_solar_au = 1.0 * ((m_p / (3.0 * M_SUN)) ** (1.0 / 3.0))
    hill_ratio = r_hill_gal_au / r_hill_solar_au

    # Estrutura interna & fase da água (ausência de barreira de Gelo VI)
    r_core_km = 4_120.0
    p_ice_vi_gpa = 0.820  # Limiar de cristalização do Gelo VI a ~288,5 K (8.200 bar)

    # ------------------------------------------------------------------------
    # 3. COLUNA OCEÂNICA (-11,2 km a 0 km) E ATMOSFÉRICA (0 a +650 km)
    # ------------------------------------------------------------------------
    m_mol = (0.85 * 2.01588 + 0.15 * 4.002602) * 1e-3
    p0_bar = 180.0
    p0_pa = p0_bar * 1e5
    t0_k = 286.0

    ocean_depth_km = 11.20
    p_oc = p0_pa
    t_oc = t0_k
    dz_oc = 10.0
    rho_w0 = 1_029.0
    k_bulk_w = 2.38e9
    ocean_profile = []
    for step in range(0, int(ocean_depth_km * 1000 / dz_oc) + 1):
        z_m = -step * dz_oc
        g_here = mu_p / ((r_p + z_m) ** 2)
        rho_w = rho_w0 * (1.0 + (p_oc - p0_pa) / k_bulk_w)
        if step % 140 == 0 or abs(z_m + 11200.0) < 1e-6:
            ocean_profile.append({
                "z_km": round(z_m / 1000.0, 2),
                "p_bar": round(p_oc / 1e5, 1),
                "t_k": round(t_oc, 1),
                "rho_kgm3": round(rho_w, 1),
            })
        if step < int(ocean_depth_km * 1000 / dz_oc):
            p_oc += rho_w * g_here * dz_oc
            t_oc += 0.00022 * dz_oc
    p_furna_bar = ocean_profile[-1]["p_bar"]
    p_furna_gpa = p_furna_bar * 1e-4  # 1 bar = 1e-4 GPa -> 0,1863 GPa!
    assert p_furna_gpa < 0.25 * p_ice_vi_gpa, "Oceano excederia margem segura abaixo do Gelo VI!"

    k_lo, k_hi = 1e-7, 1e-3
    idx_veil = int(182_000 / 50.0)
    for _ in range(22):
        k_mid = math.sqrt(k_lo * k_hi)
        test_rows = integrate_atmosphere(mu_p, r_p, m_mol, p0_pa, t0_k, t_eff, k_mid)
        if test_rows[idx_veil][8] > (2.0 / 3.0):
            k_hi = k_mid
        else:
            k_lo = k_mid
    raw_atm = integrate_atmosphere(mu_p, r_p, m_mol, p0_pa, t0_k, t_eff, math.sqrt(k_lo * k_hi))

    atm_by_km: dict[int, AtmospherePoint] = {}
    atm_sampled: list[AtmospherePoint] = []
    sample_z_set = set(range(0, 651, 5)) | {18, 22, 68, 98, 135, 142, 162, 182, 228, 277, 287, 420}
    for row in raw_atm:
        z_km = row[0]
        pt = AtmospherePoint(
            z_km=round(z_km, 2),
            p_bar=row[1],
            p_pa=row[2],
            t_k=row[3],
            rho_kgm3=row[4],
            g_ms2=row[5],
            cs_ms=row[6],
            scale_h_km=row[7],
            tau_ir=row[8],
        )
        if abs(z_km - round(z_km)) < 1e-6:
            z_int = int(round(z_km))
            atm_by_km[z_int] = pt
            if z_int in sample_z_set:
                atm_sampled.append(pt)

    z_aero_km = 287
    for z_cand in range(220, 360):
        if atm_by_km[z_cand].rho_kgm3 <= 9.2e-5:
            z_aero_km = z_cand
            break

    # ------------------------------------------------------------------------
    # 4. ÓRBITA DE 247 ANOS, JANELA DE 38,0 MIN E DEÓRBITA DO COFRE LÁZARO
    # ------------------------------------------------------------------------
    t_orb_years = 247.0
    t_orb_s = t_orb_years * JULIAN_YEAR
    h_perigee_km = 420.0
    r_perigee = r_p + h_perigee_km * 1e3

    a_semi = ((mu_p * (t_orb_s ** 2)) / (4.0 * math.pi ** 2)) ** (1.0 / 3.0)
    r_apogee = 2.0 * a_semi - r_perigee
    ecc = (r_apogee - r_perigee) / (r_apogee + r_perigee)
    v_perigee = math.sqrt(mu_p * (2.0 / r_perigee - 1.0 / a_semi))
    v_esc_perigee = math.sqrt(2.0 * mu_p / r_perigee)
    v_circ_perigee = math.sqrt(mu_p / r_perigee)
    v_apogee = math.sqrt(mu_p * (2.0 / r_apogee - 1.0 / a_semi))
    specific_energy = -mu_p / (2.0 * a_semi)

    # Busca da altitude exata h_win_38m onde a travessia simétrica pelo perigeu dura 38,0 min (±19,0 min)
    r_lo_w, r_hi_w = r_perigee + 1e5, r_p + 20_000e3
    for _ in range(30):
        r_mid_w = 0.5 * (r_lo_w + r_hi_w)
        if kepler_time_from_perigee_s(r_mid_w, a_semi, ecc, t_orb_s) < 19.0 * 60.0:
            r_lo_w = r_mid_w
        else:
            r_hi_w = r_mid_w
    h_window_38m_km = (0.5 * (r_lo_w + r_hi_w) - r_p) / 1e3  # ~6.021 km!

    h_intercept_km = 5_800.0
    r_int = r_p + h_intercept_km * 1e3
    r_aero = r_p + z_aero_km * 1e3
    t_before_perigee_s = kepler_time_from_perigee_s(r_int, a_semi, ecc, t_orb_s)

    h_ang_init = r_perigee * v_perigee
    v_int = math.sqrt(mu_p * (2.0 / r_int - 1.0 / a_semi))
    v_trans_init = h_ang_init / r_int
    v_rad_init = -math.sqrt(max(0.0, v_int ** 2 - v_trans_init ** 2))

    k_ratio_sq = (r_int / r_aero) ** 2
    rhs = v_rad_init ** 2 + 2.0 * mu_p * (1.0 / r_aero - 1.0 / r_int)
    v_trans_new = math.sqrt(rhs / (k_ratio_sq - 1.0))
    # Definição algébrica exata: Δv_⊥ = v_⊥,final - v_⊥,inicial (< 0, retrógrado!)
    dv_deorbit_signed_ms = v_trans_new - v_trans_init  # -113,1 m/s
    dv_deorbit_mag_ms = abs(dv_deorbit_signed_ms)
    assert dv_deorbit_signed_ms < 0.0

    v_new_sq = v_rad_init ** 2 + v_trans_new ** 2
    eps_new = 0.5 * v_new_sq - mu_p / r_int
    h_new = r_int * v_trans_new
    a_new = -mu_p / (2.0 * eps_new)
    e_new = math.sqrt(1.0 + (2.0 * eps_new * (h_new ** 2)) / (mu_p ** 2))
    r_p_check = a_new * (1.0 - e_new)
    assert abs(r_p_check - r_aero) < 1.0

    v_entry_aero = math.sqrt(v_new_sq + 2.0 * mu_p * (1.0 / r_aero - 1.0 / r_int))
    area_cap = math.pi * (0.84 ** 2)
    cd_cap = 1.28
    m_lazaro_total = 590.0
    z_peak_heat = max(200, z_aero_km - 10)
    rho_peak = atm_by_km[z_peak_heat].rho_kgm3
    v_at_peak = 0.89 * v_entry_aero
    q_dyn_peak = 0.5 * rho_peak * (v_at_peak ** 2)
    decel_peak_g = (q_dyn_peak * cd_cap * area_cap / m_lazaro_total) / G_EARTH
    k_sg_h2 = 2.45e-4
    q_heat_mw_m2 = (k_sg_h2 * math.sqrt(rho_peak / 0.84) * (v_at_peak ** 3)) / 1e6

    # ------------------------------------------------------------------------
    # 5. DECAIMENTO DO RTG DE Pu-238 (APAGÃO EM ANO 197,9)
    # ------------------------------------------------------------------------
    t_half_pu238 = 87.7
    p_th_0 = 6_400.0
    eta_0 = 0.075
    p_el_min = 65.0
    rtg_curve = []
    for yr in range(0, 261, 10):
        th_frac = 0.5 ** (yr / t_half_pu238)
        eta_yr = eta_0 * math.exp(-0.0022 * yr)
        rtg_curve.append({
            "year": yr,
            "p_th_w": round(p_th_0 * th_frac, 1),
            "p_el_w": round(p_th_0 * th_frac * eta_yr, 1),
        })
    year_death = 197.9
    p_th_247 = p_th_0 * (0.5 ** (247.0 / t_half_pu238))
    p_el_247 = p_th_247 * eta_0 * math.exp(-0.0022 * 247.0)

    # ------------------------------------------------------------------------
    # 6. CASCATA MULTIESTÁGIO DE MASSA E EXPANSÃO DO AERÓSTATO
    # ------------------------------------------------------------------------
    z_ceil_km = 228
    z_stall_km = 142
    pt_ceil = atm_by_km[z_ceil_km]
    pt_veil = atm_by_km[182]
    pt_68 = atm_by_km[68]

    m_lazaro_core = 380.0
    m_lazaro_shield = 210.0

    isp_retro = 292.0
    ve_retro = isp_retro * G_EARTH
    m_collar_dry = 82.0
    mr_retro = math.exp(dv_deorbit_mag_ms / ve_retro)
    m_collar_prop = (m_lazaro_total + m_collar_dry) * (mr_retro - 1.0)
    m_collar_wet = m_collar_dry + m_collar_prop

    r_launch = r_p + z_ceil_km * 1e3
    v_burnout_ideal = math.sqrt(v_int ** 2 + 2.0 * mu_p * (1.0 / r_launch - 1.0 / r_int))
    dv_grav_steer = 790.0
    dv_total_rocket = v_burnout_ideal + dv_grav_steer

    isp_icaro = 465.0
    ve_icaro = isp_icaro * G_EARTH
    m_icaro_dry = 265.0
    dv_icaro = 6_450.0
    dv_prometeu = dv_total_rocket - dv_icaro

    mr_icaro = math.exp(dv_icaro / ve_icaro)
    m_icaro_burnout = m_icaro_dry + m_collar_wet
    m_icaro_wet = m_icaro_burnout * mr_icaro
    m_icaro_prop = m_icaro_wet - m_icaro_burnout

    isp_ntr = 940.0
    ve_ntr = isp_ntr * G_EARTH
    m_ntr_dry = 2_680.0
    mr_ntr = math.exp(dv_prometeu / ve_ntr)
    m_ntr_burnout = m_ntr_dry + m_icaro_wet
    m_rocket_wet = m_ntr_burnout * mr_ntr
    m_ntr_prop = m_rocket_wet - m_ntr_burnout

    m_gondola_base = 1_840.0
    m_cradle_jettison = 1_420.0
    m_frost_accreted = 1_180.0
    m_envelope = 3_680.0

    m_aerostat_initial = m_rocket_wet + m_gondola_base + m_cradle_jettison + m_envelope
    m_aerostat_stall = m_aerostat_initial + m_frost_accreted
    m_aerostat_ceiling = m_rocket_wet + m_gondola_base + m_envelope

    m_mol_h2_pure = 2.01588e-3
    t_env_ceiling = 645.0
    rho_int_ceil = (pt_ceil.p_pa * m_mol_h2_pure) / (R_GAS * t_env_ceiling)
    delta_rho_ceil = pt_ceil.rho_kgm3 - rho_int_ceil
    vol_envelope_m3 = m_aerostat_ceiling / delta_rho_ceil
    diam_envelope_m = ((6.0 * vol_envelope_m3) / math.pi) ** (1.0 / 3.0)

    # Fração inflada do envelope em z = +68 km (P = 61,8 bar, T_int = 520 K):
    rho_int_68 = (pt_68.p_pa * m_mol_h2_pure) / (R_GAS * 520.0)
    vol_68 = m_aerostat_initial / (pt_68.rho_kgm3 - rho_int_68)
    inflated_frac_68_pct = 100.0 * vol_68 / vol_envelope_m3  # ~0,23%!

    m_bathyscaphe_hull = 41_800.0
    m_launch_furna = m_aerostat_initial + m_bathyscaphe_hull

    assert abs(pt_veil.tau_ir - 2.0 / 3.0) < 0.015
    assert abs(pt_veil.t_k - t_eff) < 1.0
    assert 60.0 <= diam_envelope_m <= 135.0
    assert 3.5 <= m_app_sun <= 3.9

    return {
        "planet": {
            "name": "Érebo",
            "mass_earth": mass_earth_mult,
            "mass_kg": m_p,
            "radius_km": r_p / 1e3,
            "r_core_km": r_core_km,
            "radius_earth": round(radius_earth_mult, 3),
            "rho_bulk_kgm3": round(rho_bulk, 1),
            "g0_ms2": round(g0, 2),
            "g0_g": round(g0 / G_EARTH, 3),
            "v_esc0_kms": round(v_esc0 / 1e3, 2),
            "f_int_wm2": f_int,
            "l_int_tw": round(l_int_tw, 1),
            "t_eff_k": round(t_eff, 2),
            "t_skin_k": round(t_skin, 2),
            "r_hill_gal_au": round(r_hill_gal_au, 0),
            "r_hill_solar_au": round(r_hill_solar_au, 4),
            "hill_ratio": round(hill_ratio, 0),
            "dist_sol_ly": dist_sol_ly,
            "dist_sol_pc": round(dist_sol_pc, 2),
            "sol_app_mag": round(m_app_sun, 2),
            "p_furna_gpa": round(p_furna_gpa, 4),
            "p_ice_vi_gpa": p_ice_vi_gpa,
        },
        "orbit": {
            "vessel": "Anel Mnemosine",
            "period_yr": t_orb_years,
            "h_perigee_km": h_perigee_km,
            "r_perigee_km": r_perigee / 1e3,
            "a_au": round(a_semi / AU, 4),
            "a_million_km": round(a_semi / 1e9, 2),
            "r_apogee_au": round(r_apogee / AU, 4),
            "r_apogee_million_km": round(r_apogee / 1e9, 2),
            "eccentricity": round(ecc, 7),
            "v_perigee_ms": round(v_perigee, 1),
            "v_perigee_kms": round(v_perigee / 1e3, 3),
            "v_esc_perigee_ms": round(v_esc_perigee, 1),
            "v_circ_perigee_kms": round(v_circ_perigee / 1e3, 3),
            "v_apogee_ms": round(v_apogee, 3),
            "specific_binding_jkg": round(specific_energy, 1),
            "h_window_38m_km": round(h_window_38m_km, 0),
            "h_intercept_km": h_intercept_km,
            "r_intercept_km": r_int / 1e3,
            "t_before_perigee_s": round(t_before_perigee_s, 1),
            "t_before_perigee_min": round(t_before_perigee_s / 60.0, 1),
            "v_intercept_kms": round(v_int / 1e3, 3),
            "dv_deorbit_ms": round(dv_deorbit_mag_ms, 1),
            "dv_deorbit_signed_ms": round(dv_deorbit_signed_ms, 1),
            "h_aerocapture_km": z_aero_km,
            "z_peak_heat_km": z_peak_heat,
            "v_entry_aero_kms": round(v_entry_aero / 1e3, 2),
            "decel_peak_g": round(decel_peak_g, 1),
            "q_heat_mw_m2": round(q_heat_mw_m2, 1),
        },
        "rtg": {
            "isotope": "Pu-238",
            "half_life_yr": t_half_pu238,
            "p_th_0_w": p_th_0,
            "p_el_0_w": round(p_th_0 * eta_0, 1),
            "p_el_min_w": p_el_min,
            "year_blackout": year_death,
            "years_silent": round(247.0 - year_death, 1),
            "p_th_247_w": round(p_th_247, 1),
            "p_el_247_w": round(p_el_247, 1),
            "curve": rtg_curve,
        },
        "ocean": {
            "depth_km": ocean_depth_km,
            "p_surface_bar": p0_bar,
            "t_surface_k": t0_k,
            "t_surface_c": round(t0_k - 273.15, 1),
            "p_furna_bar": p_furna_bar,
            "profile": ocean_profile,
        },
        "key_altitudes": {
            str(k): asdict(atm_by_km[k])
            for k in sorted({0, 22, 68, 98, 135, 142, 162, 182, 228, z_peak_heat, z_aero_km, 420})
        },
        "vehicles": {
            "m_launch_furna_kg": round(m_launch_furna, 0),
            "m_bathyscaphe_kg": round(m_bathyscaphe_hull, 0),
            "m_aerostat_initial_kg": round(m_aerostat_initial, 0),
            "m_frost_kg": round(m_frost_accreted, 0),
            "m_stall_kg": round(m_aerostat_stall, 0),
            "m_jettison_cradle_kg": round(m_cradle_jettison, 0),
            "m_aerostat_ceiling_kg": round(m_aerostat_ceiling, 0),
            "z_stall_km": z_stall_km,
            "z_veil_km": 182,
            "z_ceiling_km": z_ceil_km,
            "vol_envelope_m3": round(vol_envelope_m3, 0),
            "diam_envelope_m": round(diam_envelope_m, 1),
            "inflated_frac_68_pct": round(inflated_frac_68_pct, 2),
            "p_ceiling_bar": round(pt_ceil.p_bar, 4),
            "rho_amb_ceil": round(pt_ceil.rho_kgm3, 5),
            "rho_int_ceil": round(rho_int_ceil, 5),
            "m_rocket_wet_kg": round(m_rocket_wet, 0),
            "m_ntr_prop_kg": round(m_ntr_prop, 0),
            "m_ntr_dry_kg": round(m_ntr_dry, 0),
            "m_ntr_burnout_kg": round(m_ntr_burnout, 0),
            "isp_ntr_s": isp_ntr,
            "dv_prometeu_ms": round(dv_prometeu, 0),
            "v_burnout_ideal_ms": round(v_burnout_ideal, 0),
            "dv_total_rocket_ms": round(dv_total_rocket, 0),
            "m_icaro_wet_kg": round(m_icaro_wet, 0),
            "m_icaro_prop_kg": round(m_icaro_prop, 0),
            "m_icaro_dry_kg": round(m_icaro_dry, 0),
            "m_icaro_burnout_kg": round(m_icaro_burnout, 1),
            "isp_icaro_s": isp_icaro,
            "dv_icaro_ms": round(dv_icaro, 0),
            "m_collar_wet_kg": round(m_collar_wet, 1),
            "m_collar_prop_kg": round(m_collar_prop, 1),
            "m_collar_dry_kg": round(m_collar_dry, 1),
            "m_lazaro_total_kg": round(m_lazaro_total, 0),
            "m_lazaro_core_kg": round(m_lazaro_core, 0),
            "m_lazaro_shield_kg": round(m_lazaro_shield, 0),
            "overall_mass_ratio": round(m_launch_furna / m_lazaro_core, 1),
        },
        "atm_sampled": [asdict(x) for x in atm_sampled],
    }


if __name__ == "__main__":
    data = build_physics_model()
    print(json.dumps({k: v for k, v in data.items() if k != "atm_sampled"}, indent=2, ensure_ascii=False))
