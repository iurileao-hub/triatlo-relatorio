"""Todos os números da peça saem daqui. Rode `python3 fisica.py` para ver o quadro."""
import math

# ---------- constantes (SI) ----------
G = 6.67430e-11
c = 299_792_458.0
h = 6.62607015e-34
kB = 1.380649e-23
sigma = 5.670374e-8
AU = 1.495978707e11
LY = 9.4607304725808e15
YR = 365.25 * 86400
GM_SUN = 1.32712440018e20
R_SUN = 6.957e8
L_SUN = 3.828e26
S0 = 1361.0                      # constante solar, W/m²
R_EARTH = 6.371e6

# ---------- lente solar ----------
rs = 2 * GM_SUN / c**2           # raio de Schwarzschild do Sol (m)
defl_limbo = 2 * rs / R_SUN      # 4GM/(c² R)  (rad)
z_min = R_SUN**2 / (2 * rs)      # distância focal mínima (m)
Z = 650 * AU                     # posição da Pupila na linha
b = math.sqrt(2 * rs * Z)        # parâmetro de impacto do anel a 650 UA
theta = b / Z                    # raio angular do anel visto da sonda
ang_sol = R_SUN / Z

LAM = 656.4614e-9                # H-alfa no vácuo (m)
k = 2 * math.pi / LAM
mu0 = 4 * math.pi**2 * rs / LAM  # ganho no eixo (fonte pontual)
psf_zero = 2.404826 / (k * theta)  # 1º zero de J0² (m)
a = 0.5                          # raio do espelho da Pupila (m)
ganho_medio = 2 * b / a          # ganho médio sobre a abertura
A_eff = 2 * math.pi * a * b      # área efetiva = anel de raio b e largura a
D_equiv = math.sqrt(4 * A_eff / math.pi)

# ---------- estrela Aracê (fictícia) ----------
D_LY = 17.0
d = D_LY * LY
M_A = 0.80; R_A = 0.75; L_A = 0.35
T_A = 5772 * (L_A / R_A**2) ** 0.25
rsA = 2 * GM_SUN * M_A / c**2
zminA = (R_A * R_SUN)**2 / (2 * rsA)
ZA = 800 * AU                    # suposição: retina/transmissor deles a 800 UA de Aracê
bA = math.sqrt(2 * rsA * ZA)
A_effA = 2 * math.pi * a * bA    # supondo transmissor com o mesmo espelho de 1 m
escala_nossa = Z / d             # imagem de um objeto em Aracê no nosso plano focal
escala_deles = ZA / d
img_estrela = R_A * R_SUN * escala_nossa   # raio (m)
a_planeta = math.sqrt(L_A)                 # UA, mesma insolação da Terra
P_planeta_d = math.sqrt(a_planeta**3 / M_A) * 365.25
R_PL = 1.12 * R_EARTH
img_planeta = R_PL * escala_nossa
orbita_planeta_img = a_planeta * AU * escala_nossa
v_img_planeta = 2 * math.pi * orbita_planeta_img / (P_planeta_d * 86400)
img_terra = R_EARTH * escala_deles
orbita_terra_img = AU * escala_deles
v_img_terra = 2 * math.pi * orbita_terra_img / YR

# ---------- enlace (duas lentes) ----------
P_T = 1e-3                       # potência inferida do transmissor
razao = A_eff * A_effA / (LAM * d)**2
P_R = P_T * razao
E_FOTON = h * c / LAM
fotons_pico = P_R / E_FOTON
sem_lente = (math.pi * a**2)**2 / (LAM * d)**2
P_sem_lente = P_R / sem_lente    # potência que seria necessária sem nenhuma lente
# fluxo do feixe no eixo e na órbita da Terra
fluxo_eixo = P_T * A_effA / (LAM * d)**2               # W/m² no eixo (antes da nossa lente)
phi_T = AU / d
frac_terra = 2 / (math.pi * k * bA * phi_T)
A10 = math.pi * 5**2
fotons_terra_10m = fluxo_eixo * frac_terra * A10 / E_FOTON
dias_por_foton = 1 / fotons_terra_10m / 86400

# estrela no mesmo canal espectral
def planck_lam(lam, T):
    return 2 * h * c**2 / lam**5 / (math.exp(h * c / (lam * kB * T)) - 1)
F_lam = math.pi * planck_lam(LAM, T_A) * (R_A * R_SUN / d)**2   # W/m²/m
V_RAD = -12.0e3                  # Aracê se aproxima do Sol a 12 km/s
lam_linha_estrela = LAM * (1 + V_RAD / c)
dlam_sinal = LAM - lam_linha_estrela
def perfil_halfa(dl):            # intensidade residual (contínuo = 1); suposição: núcleo a 0,30
    return 1 - 0.70 / (1 + (dl / 0.040e-9)**2) * math.exp(-(dl / 0.5e-9)**2) - 0.0
CANAL = 0.002e-9
resid = perfil_halfa(dlam_sinal)
P_estrela_canal = F_lam * resid * CANAL * math.pi * a**2 * (2 * b / img_estrela)
fotons_estrela = P_estrela_canal / E_FOTON
contraste_pico = P_R / P_estrela_canal
rho_igual = P_R * a / (2 * P_estrela_canal)   # onde sinal(ρ) = estrela: P_R·(a/2ρ)

# ---------- vela e trajetória ----------
SIG_CRIT = 2 * S0 / c / (GM_SUN / AU**2) * 1000   # g/m² para β=1 (refletor ideal)
BETA = 0.60
sig = SIG_CRIT / BETA
M_SONDA = 20.0
A_vela = M_SONDA / (sig / 1000)
L_vela = math.sqrt(A_vela)
RP = 0.1 * AU
v_af = math.sqrt(2 * GM_SUN * RP / (AU * (AU + RP)))     # no afélio (1 UA) da órbita de queda
v_p = v_af * AU / RP
mu_ef = GM_SUN * (1 - BETA)
v_inf = math.sqrt(v_p**2 - 2 * mu_ef / RP)
v_inf_auyr = v_inf * YR / AU
fluxo_peri = S0 * (AU / RP)**2
ALFA, EPS_F, EPS_T = 0.08, 0.05, 0.60
T_vela = (ALFA * fluxo_peri / (sigma * (EPS_F + EPS_T)))**0.25
V1 = 16.9e3

def tempo_ate(r_alvo):
    """tempo (anos) do periélio até r_alvo, hipérbole com μ efetivo"""
    eps = v_p**2 / 2 - mu_ef / RP
    a_h = -mu_ef / (2 * eps)                 # negativo
    e = 1 - RP / a_h
    A = -a_h
    coshF = (r_alvo / A + 1) / e
    F = math.acosh(coshF)
    M = e * math.sinh(F) - F
    n = math.sqrt(mu_ef / A**3)
    return M / n / YR

T_LANC = 2049 + (31 + 28 + 13.5) / 365.25        # 14/mar/2049
T_PERI = 2050 + (151 + 15) / 365.25              # 15/jun/2050
def ano_em(r_ua):
    return T_PERI + tempo_ate(r_ua * AU)
def r_em(t):
    if t <= T_PERI:
        return None
    lo, hi = 0.1, 5000
    for _ in range(80):
        m = (lo + hi) / 2
        if ano_em(m) < t: lo = m
        else: hi = m
    return lo
t_548 = ano_em(z_min / AU)
t_650 = ano_em(650)
t_dia_luz = ano_em(173.14)
def r_v1(t): return 173.14 + 3.57 * (t - (2026 + 320 / 365.25))
lo, hi = 2051.0, 2100.0
for _ in range(80):
    m = (lo + hi) / 2
    if r_em(m) < r_v1(m): lo = m
    else: hi = m
t_v1 = lo
luz_650 = 650 * AU / c

# ---------- mensagem ----------
PIX = 128
bits_quadro = PIX * PIX * 8
bps = bits_quadro / 3600
n_pix_disco = sum(1 for i in range(PIX) for j in range(PIX)
                  if ((i + 0.5 - PIX / 2)**2 + (j + 0.5 - PIX / 2)**2) <= (PIX / 2)**2)
km_pix = 2 * R_EARTH / PIX / 1000
passo_retina = 2 * img_terra / PIX
atraso_extra_d = (2 * ZA + Z) / c / 86400   # dias além de 2d/c
ida_volta = 2 * D_LY

# resposta
P_RESP = 2.0
P_resp_chega = P_RESP * razao
P_terra_equiv = P_RESP * ganho_medio        # da Terra, espelho de 1 m, sem a nossa lente

if __name__ == "__main__":
    def p(n, v, u=""): print(f"{n:34s} {v:.6g} {u}")
    p("rs sol", rs, "m"); p("deflexão limbo", math.degrees(defl_limbo) * 3600, "arcsec")
    p("z_min", z_min / AU, "UA"); p("b a 650", b / R_SUN, "R_sol"); p("anel 650", math.degrees(theta) * 3600, "arcsec")
    p("sol angular 650", math.degrees(ang_sol) * 3600, "arcsec")
    p("mu0", mu0); p("psf 1º zero", psf_zero * 100, "cm"); p("ganho médio 1m", ganho_medio)
    p("A_eff", A_eff, "m²"); p("D equiv", D_equiv / 1000, "km")
    p("T Aracê", T_A, "K"); p("zmin Aracê", zminA / AU, "UA"); p("bA", bA / (R_A * R_SUN), "R_A")
    p("img estrela raio", img_estrela / 1000, "km"); p("a planeta", a_planeta, "UA"); p("P planeta", P_planeta_d, "d")
    p("img planeta raio", img_planeta, "m"); p("orb planeta img", orbita_planeta_img / 1e3, "km"); p("v img planeta", v_img_planeta, "m/s")
    p("img terra raio", img_terra, "m"); p("orb terra img", orbita_terra_img / 1e3, "km"); p("v img terra", v_img_terra, "m/s")
    p("razão enlace", razao); p("P_R", P_R, "W"); p("fótons pico", fotons_pico, "/s")
    p("P sem lente", P_sem_lente, "W"); p("frac terra", frac_terra); p("fótons 10m terra", fotons_terra_10m, "/s"); p("dias/fóton", dias_por_foton)
    p("T Aracê", T_A); p("F_lam", F_lam * 1e-9, "W/m²/nm"); p("dlam sinal", dlam_sinal * 1e9, "nm"); p("resid", resid)
    p("P estrela canal", P_estrela_canal, "W"); p("fótons estrela", fotons_estrela); p("contraste pico", contraste_pico); p("rho igual", rho_igual / 1e3, "km")
    p("sig crit", SIG_CRIT, "g/m²"); p("sig", sig); p("A vela", A_vela); p("L vela", L_vela)
    p("v afélio", v_af / 1e3, "km/s"); p("v_p", v_p / 1e3); p("v_inf", v_inf / 1e3); p("v_inf UA/a", v_inf_auyr); p("v_inf/V1", v_inf / V1)
    p("fluxo peri", fluxo_peri / 1e3, "kW/m²"); p("T vela", T_vela, "K")
    p("t lanc", T_LANC); p("t peri", T_PERI); p("t 548", t_548); p("t 650", t_650); p("t dia-luz", t_dia_luz); p("t V1", t_v1); p("r V1", r_em(t_v1))
    p("luz 650 h", luz_650 / 3600)
    p("bits quadro", bits_quadro); p("bps", bps); p("pix disco", n_pix_disco); p("km/pix", km_pix); p("passo retina", passo_retina)
    p("atraso extra d", atraso_extra_d); p("P resp chega", P_resp_chega); p("P terra equiv", P_terra_equiv)
    for r in (5, 30, 40, 100, 122, 200, 300, 400, 500): p(f"ano em {r} UA", ano_em(r))
