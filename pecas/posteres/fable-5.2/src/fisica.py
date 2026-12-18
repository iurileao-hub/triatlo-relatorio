# -*- coding: utf-8 -*-
"""Física de "O que a luz não alcança".

Tudo o que aparece no pôster sai daqui: relatividade restrita aplicada a uma
nave com aceleração própria constante (movimento hiperbólico), mais a equação
do foguete para um motor de fótons ideal. Unidades internas: anos (tempo) e
anos-luz (distância), com c = 1. "Dia" = 86 400 s; "ano" = 365,25 dias.
"""
import math

C = 299_792_458.0          # m/s
G = 9.80665                # m/s²  (1 g padrão)
DIA = 86_400.0             # s
ANO_D = 365.25             # dias
ANO = ANO_D * DIA          # s
AL = C * ANO               # m

# --- a escala de tudo: T = c/g ------------------------------------------------
T_S = C / G                # s
T_D = T_S / DIA            # dias  (353,8)
T = T_S / ANO              # anos  (0,9687)  == distância do horizonte em anos-luz

# --- a viagem -----------------------------------------------------------------
D = 11.9                   # anos-luz, Sol -> Tau Ceti
PHI1 = math.acosh(1 + D / (2 * T))     # rapidez na virada
TAU1 = PHI1 * T                         # anos de bordo até a virada
TAU1_D = TAU1 * ANO_D
T1 = T * math.sinh(PHI1)                # anos na Terra até a virada
X1 = D / 2
BETA_MAX = math.tanh(PHI1)
GAMMA_MAX = math.cosh(PHI1)
K_MAX = math.exp(PHI1)                  # fator Doppler máximo (esticamento)
TAU_CHEG = 2 * TAU1
TAU_CHEG_D = TAU_CHEG * ANO_D
T_CHEG = 2 * T1
RAZAO_MASSA = math.exp(2 * PHI1)

# --- linha de mundo da nave ----------------------------------------------------
def nave(tau):
    """(t, x) no referencial da Terra para o tempo de bordo tau (anos)."""
    if tau <= TAU1:
        f = tau / T
        return T * math.sinh(f), T * (math.cosh(f) - 1)
    if tau <= TAU_CHEG:
        psi = PHI1 - (tau - TAU1) / T
        return T_CHEG - T * math.sinh(psi), D - T * (math.cosh(psi) - 1)
    return T_CHEG + (tau - TAU_CHEG), D

def rapidez(tau):
    if tau <= TAU1:
        return tau / T
    if tau <= TAU_CHEG:
        return PHI1 - (tau - TAU1) / T
    return 0.0

def tau_de_t(t):
    """Tempo de bordo simultâneo (referencial da Terra) ao instante t da Terra."""
    if t <= T1:
        return T * math.asinh(t / T)
    if t <= T_CHEG:
        psi = math.asinh((T_CHEG - t) / T)
        return TAU1 + (PHI1 - psi) * T
    return TAU_CHEG + (t - T_CHEG)

# --- sinais Terra -> nave ------------------------------------------------------
U1 = T * (1 - math.exp(-PHI1))          # último instante de emissão que chega antes da virada
U_CHEG = 2 * U1                         # emissão que chega junto com a chegada (= T_CHEG - D)

def recepcao_na_nave(te):
    """Tempo de bordo em que chega a luz emitida da Terra em te (anos)."""
    if te < U1:
        return -T * math.log(1 - te / T)
    if te < U_CHEG:
        e = te / T - 1 + 2 * math.exp(-PHI1)      # = e^{-psi}
        psi = -math.log(e)
        return TAU1 + (PHI1 - psi) * T
    return TAU_CHEG + (te + D - T_CHEG)

def terra_na_tela(tau):
    """Instante da Terra cuja luz chega à nave no tempo de bordo tau."""
    t, x = nave(tau)
    return t - x

# --- sinais nave -> Terra ------------------------------------------------------
def recepcao_na_terra(tau):
    t, x = nave(tau)
    return t + x

def nave_na_tela(tr):
    """Tempo de bordo que a Terra está vendo no instante tr (inverso de recepcao_na_terra)."""
    v1 = T * (math.exp(PHI1) - 1)
    if tr <= v1:
        return T * math.log(1 + tr / T)
    v2 = T_CHEG + D
    if tr <= v2:
        e = (T_CHEG + D + T - tr) / T           # = e^{psi}
        return TAU1 + (PHI1 - math.log(e)) * T
    return TAU_CHEG + (tr - v2)

def estica(tau):
    """Fator de esticamento Doppler (>= 1) de qualquer sinal trocado com a Terra em tau."""
    return math.exp(rapidez(tau))

# --- eventos da história -------------------------------------------------------
CARTA_TE_D = 328.75                               # dia de envio (Terra)
CARTA_TE = CARTA_TE_D / ANO_D
CARTA_TAU = recepcao_na_nave(CARTA_TE)            # chegada (bordo, anos)
CARTA_TAU_D = CARTA_TAU * ANO_D
CARTA_K = estica(CARTA_TAU)
CARTA_FOLGA_H = (TAU1_D - CARTA_TAU_D) * 24       # horas entre a carta e a virada
CARTA_ANTES_PRAZO_H = (U1 * ANO_D - CARTA_TE_D) * 24
CARTA_T, CARTA_X = nave(CARTA_TAU)

HORIZ_TAU = recepcao_na_nave(T)                   # quando a luz do dia 353,8 enfim chega
HORIZ_APOS_VIRADA_D = (HORIZ_TAU - TAU1) * ANO_D  # = T ln 2

GEMEA_FALHA = TAU1                                # a Gêmea chega ao "dia da virada" em t = tau1
GEMEA_FALHA_D = TAU1_D
NAVE_NA_FALHA_D = tau_de_t(GEMEA_FALHA) * ANO_D   # uso do motor da nave nesse instante
ANTECEDENCIA = T1 - GEMEA_FALHA                   # anos
CONFIRMA_T = GEMEA_FALHA + D                      # chega a Tau Ceti (nave já parada)
CONFIRMA_APOS_CHEG_D = (CONFIRMA_T - T_CHEG) * ANO_D
CONFIRMA_TAU_D = TAU_CHEG_D + CONFIRMA_APOS_CHEG_D
ATRASO_CERTEZA_D = CONFIRMA_TAU_D - TAU1_D

VE_VIRADA = recepcao_na_terra(TAU1)               # ano em que a Terra vê a virada
VIGILIA = VE_VIRADA - GEMEA_FALHA
VE_CHEGADA = T_CHEG + D
RESPOSTA = CONFIRMA_T + D

IDADE0 = 34.0

# --- virada acesa --------------------------------------------------------------
GIRO_MIN = 40.0
GIRO_DV = 2 * G * GIRO_MIN * 60 / math.pi         # m/s de desvio lateral
INCLINA_GRAUS = 1.0
GIRO_CORRIGE_H = GIRO_DV / (G * math.sin(math.radians(INCLINA_GRAUS))) / 3600

# --- massa e energia (motor de fótons ideal) -------------------------------------
M_SECA_T = 2_000.0                                # toneladas na chegada
M0_T = M_SECA_T * RAZAO_MASSA
M_VIRADA_T = M0_T * math.exp(-PHI1)
COMB_T = M0_T - M_SECA_T
ANTIMAT_T = COMB_T / 2
ENERGIA_J = COMB_T * 1000 * C * C
POT_KG = G * C                                    # W por kg de nave
POT0_W = M0_T * 1000 * POT_KG
SOL_NA_TERRA_W = 1361.0 * math.pi * 6.371e6 ** 2  # luz do Sol interceptada pela Terra
ENERGIA_ANOS_SOL_TERRA = ENERGIA_J / SOL_NA_TERRA_W / ANO

def massa_t(tau):
    return M0_T * math.exp(-min(tau, TAU_CHEG) / T)

# --- meio interestelar na proa -----------------------------------------------------
N_H = 1.0e5                                       # átomos de H por m³ (0,1 por cm³, suposto)
MP_MEV = 938.272
E_PROTON_GEV = (GAMMA_MAX - 1) * MP_MEV / 1000
FLUXO_PROA = GAMMA_MAX * BETA_MAX * C * N_H * (GAMMA_MAX - 1) * MP_MEV * 1.602176634e-13  # W/m²
FLUXO_SOIS = FLUXO_PROA / 1361.0

LASER_UM = 1.55
LASER_CHEGA_UM = LASER_UM * CARTA_K

if __name__ == "__main__":
    for k, v in sorted(globals().items()):
        if k.isupper() and isinstance(v, (int, float)):
            print(f"{k:24s} {v:,.6g}")
    print("nave vista da Terra / bordo simultâneo:")
    for t in (CARTA_TE, T, GEMEA_FALHA, CARTA_T, T1, VE_VIRADA, T_CHEG, CONFIRMA_T, VE_CHEGADA):
        print(f"  t={t:8.4f} a ({t*ANO_D:8.1f} d)  bordo={tau_de_t(t)*ANO_D:8.1f} d  na tela da Terra: dia {nave_na_tela(t)*ANO_D:8.1f}")
    for tau_d in (0, T_D, 2*T_D, TAU1_D):
        tau = tau_d/ANO_D
        print(f"  bordo {tau_d:7.1f}: k={estica(tau):6.3f} beta={math.tanh(rapidez(tau)):.5f} massa={massa_t(tau):10.0f} t  P={massa_t(tau)*1000*POT_KG:.3e} W")
