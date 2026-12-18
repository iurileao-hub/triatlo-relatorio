# -*- coding: utf-8 -*-
"""A bancada da Gêmea: dados (fictícios, com semente fixa) e os dois ajustes em disputa.

Margem para religar (100 = estrutura da bobina nova; 0 = trinca na rampa de religamento).
  verdade do mundo da história:  M(h) = 100 - A_PROJ*f(h) - K_REAL*h
  f(h) = 1 - exp(-h/T)  -> dose de radiação acumulada: satura, porque a potência do
                           motor cai junto com a massa da nave (mesmo e^{-tau/T}).
  comitê: só dose, com coeficiente livre     M = 100 - A*f(h)
  Dalva : dose prevista + reta que não satura M = 100 - A_PROJ*f(h) - k*h
"""
import math, random
from fisica import T_D, TAU1_D

A_PROJ = 40.0
K_REAL = 0.085
SIGMA = 2.5
PASSO = 8
ULTIMO = 328
SEMENTE = 11

def f(h):
    return 1 - math.exp(-h / T_D)

def verdade(h):
    return 100 - A_PROJ * f(h) - K_REAL * h

def projeto(h):
    return 100 - A_PROJ * f(h)

rng = random.Random(SEMENTE)
PONTOS = [(h, verdade(h) + rng.gauss(0, SIGMA)) for h in range(PASSO, 937, PASSO)]
ANTES = [p for p in PONTOS if p[0] <= ULTIMO]
DEPOIS = [p for p in PONTOS if p[0] > ULTIMO]

# ajuste do comitê (mínimos quadrados, 1 parâmetro)
A_COM = sum(f(h) * (100 - y) for h, y in ANTES) / sum(f(h) ** 2 for h, y in ANTES)
def comite(h):
    return 100 - A_COM * f(h)
RMS_COM = math.sqrt(sum((y - comite(h)) ** 2 for h, y in ANTES) / len(ANTES))
COM_PATAMAR = 100 - A_COM
COM_VIRADA = comite(TAU1_D)

# ajuste de Dalva (mínimos quadrados, 1 parâmetro)
K_DALVA = sum(h * (100 - A_PROJ * f(h) - y) for h, y in ANTES) / sum(h * h for h, y in ANTES)
def dalva(h, k=None):
    return 100 - A_PROJ * f(h) - (K_DALVA if k is None else k) * h
RMS_DALVA = math.sqrt(sum((y - dalva(h)) ** 2 for h, y in ANTES) / len(ANTES))
SIG_K = RMS_DALVA / math.sqrt(sum(h * h for h, y in ANTES))

def cruza(fn, a=1.0, b=3000.0):
    for _ in range(80):
        m = (a + b) / 2
        if fn(m) > 0: a = m
        else: b = m
    return (a + b) / 2

ZERO_DALVA = cruza(dalva)
ZERO_CEDO = cruza(lambda h: dalva(h, K_DALVA + 2 * SIG_K))
ZERO_TARDE = cruza(lambda h: dalva(h, K_DALVA - 2 * SIG_K))
ZERO_REAL = cruza(verdade)
DALVA_VIRADA = dalva(TAU1_D)
REAL_VIRADA = verdade(TAU1_D)
MEDIDO_328 = dalva(ULTIMO)
PROJ_328 = projeto(ULTIMO)

if __name__ == "__main__":
    for s in range(1, 40):
        r = random.Random(s)
        pts = [(h, verdade(h) + r.gauss(0, SIGMA)) for h in range(PASSO, ULTIMO + 1, PASSO)]
        a = sum(f(h) * (100 - y) for h, y in pts) / sum(f(h) ** 2 for h, y in pts)
        k = sum(h * (100 - A_PROJ * f(h) - y) for h, y in pts) / sum(h * h for h, y in pts)
        rc = math.sqrt(sum((y - (100 - a * f(h))) ** 2 for h, y in pts) / len(pts))
        rd = math.sqrt(sum((y - (100 - A_PROJ * f(h) - k * h)) ** 2 for h, y in pts) / len(pts))
        z = cruza(lambda h: 100 - A_PROJ * f(h) - k * h)
        print(s, f"A={a:.1f} com939={100 - a * f(TAU1_D):.1f} k={k:.4f} zero={z:.0f} rms {rc:.2f}/{rd:.2f}")
    print("SEMENTE", SEMENTE, "A_COM", A_COM, "COM_VIRADA", COM_VIRADA, "PATAMAR", COM_PATAMAR)
    print("K", K_DALVA, "ZERO", ZERO_DALVA, ZERO_CEDO, ZERO_TARDE, "REAL", ZERO_REAL, REAL_VIRADA, "RMS", RMS_COM, RMS_DALVA)
    print("328:", MEDIDO_328, PROJ_328)
