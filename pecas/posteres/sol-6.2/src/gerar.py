"""Gera out/poster.svg. Basta executar python3 out/src/gerar.py."""

from dataclasses import dataclass
from html import escape
from pathlib import Path
import math
import random

from ceres import disk_uri


@dataclass(frozen=True)
class Mission:
    mu: float = 62.63                      # km³/s²
    ceres_radius: float = 470              # km
    orbit_radius: float = 650              # km
    lead: float = 48                       # graus
    cabin_volume: float = 120              # m³
    cabin_temp: float = 293                # K
    co2_output: float = 0.90               # kg/h
    co2_initial: float = 0.35              # kPa
    co2_limit: float = 1.80                # kPa, limite operacional da Maré
    docking: float = 8                     # min
    scrubber_flow: float = 120             # m³/h efetivos de ar no circuito fechado
    initial_mass: float = 3000            # kg
    exhaust: float = 1470                  # m/s
    heat_supply: float = 300               # MJ
    heat_per_kg: float = 4.0               # MJ/kg úteis do acumulador
    propellant_flow: float = 1.0           # kg/s durante as queimas

    @property
    def period(self):
        return math.tau * math.sqrt(self.orbit_radius ** 3 / self.mu) / 60

    @property
    def phasing(self):
        period = self.period * (1 - self.lead / 360)
        a = (self.mu * (period * 60 / math.tau) ** 2) ** (1 / 3)
        opposite = 2 * a - self.orbit_radius
        return period, a, opposite

    @property
    def dv(self):
        _, a, _ = self.phasing
        circular = math.sqrt(self.mu / self.orbit_radius)
        low_at_apo = math.sqrt(self.mu * (2 / self.orbit_radius - 1 / a))
        return (circular - low_at_apo) * 1000

    @property
    def pressure_rate(self):
        # Gás ideal, com fluxo molar em mol/h e saída em kPa/h.
        return (self.co2_output / 0.04401) * 8.314462618 * self.cabin_temp / self.cabin_volume / 1000

    def pressure(self, elapsed):
        return self.co2_initial + self.pressure_rate * elapsed / 60

    @property
    def scrubber_start(self):
        return self.phasing[0] + self.docking

    def washed_pressure(self, since_connection):
        # dp/dt = produção - (vazão efetiva / volume) * p, com t em horas.
        removal = self.scrubber_flow / self.cabin_volume
        equilibrium = self.pressure_rate / removal
        at_connection = self.pressure(self.scrubber_start)
        return equilibrium + (at_connection - equilibrium) * math.exp(-removal * since_connection / 60)

    @property
    def deadline(self):
        return 60 * (self.co2_limit - self.co2_initial) / self.pressure_rate

    @property
    def steam(self):
        return -self.initial_mass * math.expm1(-2 * self.dv / self.exhaust)


def decimal(value, precision):
    return f"{value:.{precision}f}".replace(".", ",")


def clock(minutes):
    minute = round(minutes)
    return f"{minute // 60:02d}:{minute % 60:02d}"


W, H = 1650, 7000 / 3
PAPER = "#f2efe3"
INK = "#17232d"
MUTED = "#47545a"
RULE = "#b2b4a9"
NIGHT = "#101d2b"
CREAM = "#f3f0df"
ICE = "#a9c4ce"
DIM = "#728e9d"
WHITE = "#eff5ee"
LIME = "#dff377"
LIME_DARK = "#35432c"
RUST = "#a33527"

parts = []


def add(markup):
    parts.append(markup)


def attrs(**attrs):
    return " ".join(f'{name.replace("_", "-")}="{escape(str(value), quote=True)}"' for name, value in attrs.items())


def label(x, y, content, size, family="sans", fill=INK, weight=400, anchor="start", ls=None, **extra):
    properties = dict(x=f"{x:.2f}", y=f"{y:.2f}", font_size=size, fill=fill,
                      font_weight=weight, text_anchor=anchor, **{"class": family}, **extra)
    if ls is not None:
        properties["letter_spacing"] = ls
    add(f"<text {attrs(**properties)}>{escape(content)}</text>")


def lines(x, y, content, size, leading, **style):
    for index, line_text in enumerate(content):
        label(x, y + index * leading, line_text, size, **style)


def rect(x, y, width, height, fill, **style):
    add(f'<rect {attrs(x=x, y=y, width=width, height=height, fill=fill, **style)}/>')


def circle(x, y, radius, fill, **style):
    add(f'<circle {attrs(cx=f"{x:.2f}", cy=f"{y:.2f}", r=f"{radius:.2f}", fill=fill, **style)}/>')


def line(x1, y1, x2, y2, stroke, width=1, **style):
    add(f'<line {attrs(x1=f"{x1:.2f}", y1=f"{y1:.2f}", x2=f"{x2:.2f}", y2=f"{y2:.2f}", stroke=stroke, stroke_width=width, **style)}/>')


def points_path(points, stroke, width, fill="none", close=False, **style):
    start, *rest = points
    commands = [f"M{start[0]:.2f},{start[1]:.2f}"]
    commands.extend(f"L{x:.2f},{y:.2f}" for x, y in rest)
    if close:
        commands.append("Z")
    add(f'<path {attrs(d=" ".join(commands), stroke=stroke, stroke_width=width, fill=fill, **style)}/>')


def overline(x, y, content, fill=INK, anchor="start"):
    label(x, y, content, 16, family="mono", weight=500, fill=fill, ls=1.65, anchor=anchor)


def masthead():
    rect(0, 0, W, H, PAPER)
    rect(0, 0, W, H, "url(#paper-grain)")
    overline(69, 66, "CERES  /  12 NOV 2186")
    overline(1581, 66, "REGISTRO DE SOCORRO ORBITAL", anchor="end")
    line(68, 89, 1582, 89, INK, 1.35)
    label(60, 270, "O RESGATE VEIO", 220, family="display", weight=900, ls=-2.2)
    label(60, 448, "POR BAIXO", 220, family="display", weight=900, ls=-2.2)
    rect(909, 418, 30, 30, RUST)
    line(1105, 331, 1105, 450, RUST, 2.6)
    lines(1127, 350, (
        "Vinte e quatro pessoas têm",
        "três horas e meia até o limite",
        "de CO₂. Para alcançá-las, o",
        "rebocador precisa frear.",
    ), 25, 31, weight=525)


def orbit_map(mission):
    y_start, y_end = 488, 1408
    cx, cy, scale = 546, 964, 0.51
    start = math.radians(-18)
    target = start + math.radians(mission.lead)
    period_low, a_low, r_low = mission.phasing
    r_circ = mission.orbit_radius
    west = start + math.pi

    def pos(radius, angle):
        return cx + scale * radius * math.cos(angle), cy - scale * radius * math.sin(angle)

    def elliptical(angle, a, r_close, r_far, peri):
        eccentricity = (r_far - r_close) / (r_far + r_close)
        radius = a * (1 - eccentricity ** 2) / (1 + eccentricity * math.cos(angle - peri))
        return pos(radius, angle)

    def low(angle):
        return elliptical(angle, a_low, r_low, r_circ, west)

    def arrow(path, angle, color, size, width=1, backplate=NIGHT):
        before = path(angle - 0.005)
        after = path(angle + 0.005)
        tip = path(angle)
        direction = math.atan2(after[1] - before[1], after[0] - before[0])
        # Tip on the trajectory, wings aligned to the tangent.
        vx, vy = math.cos(direction), math.sin(direction)
        a = (tip[0] - size * vx - size * 0.48 * vy, tip[1] - size * vy + size * 0.48 * vx)
        b = (tip[0] - size * vx + size * 0.48 * vy, tip[1] - size * vy - size * 0.48 * vx)
        points_path([tip, a, b], backplate, width, fill=color, close=True, stroke_linejoin="round")

    rect(0, y_start, W, y_end - y_start, "url(#space-light)")
    rect(0, y_start, 1104, y_end - y_start, "url(#space-grid)")
    line(1105, 532, 1105, 1366, "#49606d", 1)
    overline(69, 551, "MAPA ORBITAL  /  CERES", fill=CREAM)
    label(70, 581, "Trajetórias e posições no plano orbital", 17, fill=ICE)
    line(69, 592, 1056, 592, DIM, 0.8, opacity=0.55)

    rng = random.Random(62)
    for _ in range(152):
        x, y = rng.uniform(70, 1057), rng.uniform(618, 1319)
        circle(x, y, rng.choice([0.55, 0.7, 1.05, 1.5]), ICE, opacity=round(rng.uniform(0.14, 0.58), 2))
    line(69, cy, 1056, cy, DIM, 0.9, opacity=0.38, stroke_dasharray="3 9")
    line(cx, 616, cx, 1318, DIM, 0.9, opacity=0.38, stroke_dasharray="3 9")

    circle(cx, cy, mission.ceres_radius * scale + 3.5, "none", stroke=DIM, stroke_width=0.9, opacity=0.63)
    disk_size = mission.ceres_radius * scale * 2
    add(f'<image x="{cx - disk_size / 2 - 0.7}" y="{cy - disk_size / 2 - 0.7}" '
        f'width="{disk_size + 1.4}" height="{disk_size + 1.4}" href="{disk_uri()}"/>')
    circle(cx, cy, 3, CREAM, opacity=0.6)
    line(cx - 12, cy, cx + 12, cy, CREAM, 0.9, opacity=0.55)
    line(cx, cy - 12, cx, cy + 12, CREAM, 0.9, opacity=0.55)
    label(cx + 16, cy + 22, "CERES", 13, family="mono", fill=CREAM, ls=1.5, opacity=0.78)

    angles = [start + math.tau * index / 720 for index in range(721)]
    encounter = start + math.tau
    points_path([pos(r_circ, target + (encounter - target) * i / 720) for i in range(721)],
                ICE, 2.1, opacity=0.83)
    points_path([low(angle) for angle in angles], "#192b25", 9)
    points_path([low(angle) for angle in angles], LIME, 4.6, stroke_linejoin="round")
    arrow(low, math.radians(76), LIME, 24, 1.2)
    arrow(low, math.radians(230), LIME, 24, 1.2)
    arrow(lambda angle: pos(r_circ, angle), math.radians(124), ICE, 19, 1.2)

    # Bracket the initial phase gap outside the trajectory.
    wedge_radius = 709
    points_path([pos(wedge_radius, start + (target - start) * i / 96) for i in range(97)],
                ICE, 1.15, opacity=0.86)
    for theta in (start, target):
        line(*pos(r_circ + 17, theta), *pos(wedge_radius + 10, theta), ICE, 1.15, opacity=0.86)
    gap_x, gap_y = pos(wedge_radius + 19, (start + target) / 2)
    label(gap_x + 4, gap_y + 13, f"{mission.lead:.0f}°", 36, family="display", fill=CREAM, weight=900)
    label(gap_x + 7, gap_y + 35, "NA PARTIDA", 13, family="mono", fill=ICE, ls=0.8)

    peri_x, peri_y = low(west)
    halfway = (target + encounter) / 2
    half_x, half_y = pos(r_circ, halfway)
    line(peri_x, peri_y, half_x, half_y, ICE, 1.2, opacity=0.67, stroke_dasharray="4 5")
    points_path([(peri_x, peri_y), (peri_x - 43, peri_y - 32), (70, peri_y - 32)], ICE, 1.1)
    circle(peri_x, peri_y, 7, NIGHT, stroke=LIME, stroke_width=3.3)
    midtime = clock(period_low / 2)
    overline(70, peri_y - 68, f"VÁRZEA  {midtime}", fill=LIME)
    label(70, peri_y - 45, f"Periastro · raio de {r_low:.0f} km", 15, fill=CREAM)

    points_path([(half_x, half_y), (half_x - 38, half_y + 44), (70, half_y + 44)], ICE, 1.1)
    circle(half_x, half_y, 6, NIGHT, stroke=ICE, stroke_width=2.5)
    overline(70, half_y + 69, f"MARÉ  {midtime}", fill=ICE)

    mar_x, mar_y = pos(r_circ, target)
    points_path([(mar_x, mar_y), (mar_x + 49, mar_y - 39), (1022, mar_y - 39)], ICE, 1.1)
    points_path([(mar_x, mar_y - 8), (mar_x + 8, mar_y), (mar_x, mar_y + 8), (mar_x - 8, mar_y)],
                NIGHT, 1, WHITE, close=True)
    overline(mar_x + 65, mar_y - 72, "MARÉ  00:00", fill=ICE)
    label(mar_x + 65, mar_y - 51, "posição inicial", 16, fill=ICE)

    tug_x, tug_y = low(start)
    points_path([(tug_x, tug_y), (tug_x + 47, tug_y + 53), (1055, tug_y + 53)], ICE, 1.1)
    circle(tug_x, tug_y, 11, NIGHT, stroke=ICE, stroke_width=2.4)
    circle(tug_x, tug_y, 5.3, LIME)
    label(tug_x + 61, tug_y + 78, "00:00 · Várzea freia", 17, fill=LIME, weight=550)
    label(tug_x + 61, tug_y + 100, f"{clock(period_low)} · reencontro", 17, fill=CREAM)

    line(69, 1328, 1056, 1328, DIM, 0.8, opacity=0.55)
    line(70, 1357, 70 + 200 * scale, 1357, CREAM, 1.5)
    for x in (70, 70 + 100 * scale, 70 + 200 * scale):
        line(x, 1351, x, 1363, CREAM, 1.5)
    label(70, 1384, "200 km", 15, family="mono", fill=CREAM)
    for x, name, sweep, color, width in (
        (252, "Várzea", 360, LIME, 4),
        (512, "Maré", 360 - mission.lead, ICE, 2),
    ):
        line(x, 1355, x + 36, 1355, color, width)
        label(x + 46, 1363, f"{sweep:.0f}°", 27, family="display", weight=900, fill=color)
        label(x + 112, 1363, name, 18, fill=CREAM)
    label(252, 1384, f"Ângulos percorridos nos primeiros {clock(period_low)}", 14, fill=ICE)
    label(1056, 1384, "Modelo kepleriano · relevo ilustrativo", 14, fill=ICE, anchor="end")

    overline(1137, 551, "01  /  A MANOBRA", fill=LIME)
    lines(1133, 630, ("A volta", "mais curta"), 78, 66,
          family="display", weight=900, fill=CREAM, ls=-0.6)
    lines(1137, 745, (
        "Iara freia o Várzea e entra numa",
        "elipse com período menor. Ele dá",
        "uma volta enquanto a Maré cruza",
        f"os {360 - mission.lead:.0f}° até o ponto da frenagem.",
    ), 24, 29, fill=CREAM)

    events = [
        ("FREIO", "00:00", (f"−{decimal(mission.dv, 2)} m/s na tangente.",)),
        ("PERIASTRO", clock(period_low / 2), (f"{r_low - mission.ceres_radius:.0f} km acima do raio médio", "de Ceres.")),
        ("ENCONTRO", clock(period_low), (f"+{decimal(mission.dv, 2)} m/s para igualar", "a velocidade da Maré.")),
    ]
    for index, (name, time, description) in enumerate(events):
        y = (854, 947, 1068)[index]
        line(1137, y, 1582, y, DIM, 0.8, opacity=0.73)
        label(1137, y + 39, time, 21, fill=LIME, family="mono", weight=700)
        label(1232, y + 36, name, 16, fill=LIME, family="mono", ls=0.7, weight=700)
        lines(1232, y + 66, description, 21, 24, fill=CREAM)

    line(1137, 1190, 1582, 1190, DIM, 0.8, opacity=0.73)
    overline(1137, 1222, "PERÍODO ORBITAL", fill=ICE)
    label(1133, 1280, "T = 2π√(a³/μ)", 43, fill=CREAM, family="mono", ls=-1.3)
    label(1138, 1323, f"Raio circular {r_circ:.0f} km · semieixo {a_low:.0f} km", 22, fill=CREAM)
    label(1138, 1354, f"μ = {decimal(mission.mu, 2)} km³/s²", 16, family="mono", fill=ICE)
    hours, minutes = divmod(round(mission.period), 60)
    label(1582, 1354, f"T circular · {hours} h {minutes:02d} min", 16, family="mono", fill=ICE, anchor="end")


def clock_chart(mission):
    meet, _, _ = mission.phasing
    dock = mission.scrubber_start
    deadline = mission.deadline

    overline(69, 1468, "02  /  O LIMITE")
    label(66, 1543, "O relógio era o ar", 80, family="display", weight=900, ls=-0.4)
    lines(70, 1589, (
        "Após o incêndio, o abrigo da Maré manteve a pressão. O lavador ficou isolado.",
        "Oito minutos após o reencontro, o Várzea acopla e liga seu lavador ao abrigo.",
        "O ar circula em circuito fechado. O lavador retira CO₂ e devolve o ar ao abrigo.",
    ), 23, 28, weight=450)
    overline(70, 1684, "PRESSÃO PARCIAL DE CO₂  ·  kPa")

    line(672, 1679, 704, 1679, LIME, 7)
    line(672, 1679, 704, 1679, LIME_DARK, 3)
    label(714, 1684, "Lavador ligado", 16, weight=550, fill=LIME_DARK)
    line(868, 1679, 900, 1679, RUST, 2.8, stroke_dasharray="7 5")
    label(910, 1684, "Sem lavador", 16, weight=550, fill=RUST)

    x0, x1 = 131, 1054
    top, bottom = 1706, 1938
    span = 255

    def x(minutes):
        return x0 + (x1 - x0) * minutes / span

    def y(pressure):
        return bottom - (bottom - top) * pressure / 2.20

    warn_y = y(mission.co2_limit)
    rect(x0, top, x1 - x0, warn_y - top, "#f4d8cc")
    for pressure in (0, 0.5, 1.0, 1.5, 2.0):
        line(x0, y(pressure), x1, y(pressure), RULE, 1, opacity=0.8)
        label(x0 - 15, y(pressure) + 5, decimal(pressure, 1), 15, family="mono", anchor="end")
    for minutes in range(0, 241, 60):
        line(x(minutes), top, x(minutes), bottom, RULE, 1, opacity=0.62)
        label(x(minutes), bottom + 26, clock(minutes), 15, family="mono", anchor="middle")

    line(x0, warn_y, x1, warn_y, RUST, 1.45, stroke_dasharray="5 5")
    label(x0 + 12, warn_y - 11, f"LIMITE OPERACIONAL · {decimal(mission.co2_limit, 2)} kPa", 14,
          family="mono", fill=RUST, weight=700, ls=0.75)
    line(x0, bottom, x1, bottom, INK, 1.3)
    line(x0, top, x0, bottom, INK, 1.3)

    for time, color, dash in ((meet, DIM, "3 5"), (dock, LIME_DARK, None),
                              (deadline, RUST, None)):
        style = {"stroke_dasharray": dash} if dash else {}
        line(x(time), y(mission.pressure(time)), x(time), bottom, color, 1.25, **style)

    line(x0, y(mission.pressure(0)), x(dock), y(mission.pressure(dock)), INK, 4)
    line(x(dock), y(mission.pressure(dock)), x1, y(mission.pressure(span)),
         RUST, 2.65, stroke_dasharray="7 5")
    wash_trace = []
    for i in range(101):
        since_connection = (span - dock) * i / 100
        wash_trace.append((x(dock + since_connection), y(mission.washed_pressure(since_connection))))
    points_path(wash_trace, LIME, 8, stroke_linejoin="round")
    points_path(wash_trace, LIME_DARK, 3.5, stroke_linejoin="round")
    final_pressure = mission.washed_pressure(span - dock)
    label(x1 - 1, y(final_pressure) + 24, f"{clock(span)} · {decimal(final_pressure, 2)} kPa", 15,
          family="mono", fill=LIME_DARK, weight=700, anchor="end")
    circle(x0, y(mission.co2_initial), 4.4, INK, stroke=PAPER, stroke_width=1.05)
    circle(x(meet), y(mission.pressure(meet)), 5, PAPER, stroke=INK, stroke_width=2.2)
    circle(x(dock), y(mission.pressure(dock)), 8, LIME, stroke=INK, stroke_width=2.5)
    circle(x(deadline), warn_y, 5.5, RUST, stroke=PAPER, stroke_width=1.4)
    y_margin = 1875
    line(x(dock), y_margin, x(deadline), y_margin, LIME_DARK, 1.5)
    for time in (dock, deadline):
        line(x(time), y_margin - 5, x(time), y_margin + 5, LIME_DARK, 1.5)
    rect(x(dock) - 80, y_margin - 10, 75, 20, PAPER)
    label(x(dock) - 10, y_margin + 5, f"≈{deadline - dock:.0f} MIN", 15, family="mono",
          fill=LIME_DARK, weight=700, anchor="end")

    # Symbols repeat in the legend, so color need not carry the distinction.
    timeline = [
        (69, 0, "Freio do Várzea", INK, INK),
        (311, meet, "Mesma órbita", PAPER, INK),
        (553, dock, "Lavador conectado", LIME, INK),
        (795, deadline, "Limite sem lavagem", RUST, RUST),
    ]
    for x_label, time, note, fill, stroke in timeline:
        line(x_label, 1983, x_label + 229, 1983, RULE, 0.8)
        circle(x_label + 6, 2006, 5.0, fill, stroke=stroke, stroke_width=1.5)
        label(x_label + 18, 2021, clock(time), 36, family="display", weight=900, fill=stroke)
        label(x_label, 2051, note, 18, fill=INK, weight=550)

    label(70, 2095,
          f"MODELO   {mission.cabin_volume:.0f} m³ · {mission.cabin_temp:.0f} K · {decimal(mission.co2_output, 2)} kg/h de CO₂ · vazão efetiva de {mission.scrubber_flow:.0f} m³/h",
          14, family="mono", fill=MUTED)
    label(1054, 2095, "TEMPOS DESDE O FREIO", 14, family="mono", fill=MUTED, anchor="end")


def fuel_story(mission):
    heat_used = mission.steam * mission.heat_per_kg
    heat_left = mission.heat_supply - heat_used
    line(1105, 1441, 1105, 2097, RULE, 1.2)
    overline(1137, 1468, "03  /  O PREÇO")
    label(1133, 1543, "O preço da volta", 74, family="display", weight=900, ls=-0.85)
    lines(1137, 1589, (
        "A água ia para a Maré. Iara desvia parte",
        "da carga para o motor a vapor. O calor",
        "vem do acumulador carregado no cais.",
    ), 23, 30, weight=450)
    label(1131, 1774, f"{mission.steam:.0f} kg", 140, family="display", weight=900, ls=-1.85)
    label(1138, 1810, "de água nas duas queimas.", 24, weight=525)

    overline(1137, 1852, f"{mission.heat_supply:.0f} MJ ÚTEIS NO ACUMULADOR")
    bar_width = 445
    used_width = bar_width * heat_used / mission.heat_supply
    rect(1137, 1865, bar_width, 30, "url(#reserve)", stroke=INK, stroke_width=1.15)
    rect(1137, 1865, used_width, 30, INK)
    label(1137, 1920, f"{heat_used:.0f} MJ  ·  duas queimas", 15, family="mono", weight=500)
    label(1582, 1920, f"{heat_left:.0f} MJ de reserva", 15, family="mono", anchor="end")

    for index, (name, value) in enumerate((
        ("Massa inicial", f"{decimal(mission.initial_mass / 1000, 2)} t"),
        ("Velocidade do jato", f"{decimal(mission.exhaust / 1000, 2)} km/s"),
        ("Δv das duas queimas", f"{decimal(2 * mission.dv, 1)} m/s"),
        ("Calor por kg de água", f"≈ {decimal(mission.heat_per_kg, 1)} MJ/kg"),
    )):
        y = 1958 + index * 36
        line(1137, y - 20, 1582, y - 20, RULE, 0.8)
        label(1137, y, name, 17, weight=500)
        label(1582, y, value, 17, family="mono", anchor="end")
    power = mission.heat_per_kg * mission.propellant_flow
    pulse = mission.steam / (2 * mission.propellant_flow)
    label(1137, 2095, f"Projeto estimado · {power:.0f} MW durante ≈{pulse:.0f} s por queima", 14, family="mono", fill=MUTED)


def ending(mission):
    dock = mission.scrubber_start
    margin = mission.deadline - dock
    rect(0, 2131, W, H - 2131, LIME)
    rect(0, 2131, W, H - 2131, "url(#paper-grain)")
    line(540, 2163, 540, 2300, LIME_DARK, 1.25)
    overline(72, 2172, "MARGEM ATÉ O LIMITE")
    label(63, 2295, f"≈{margin:.0f} MIN", 133, family="display", weight=900, ls=-1.95)
    label(579, 2215, f"ÀS {clock(dock)}, O AR COMEÇOU A MELHORAR", 53, family="display", weight=900, ls=0.2)
    lines(583, 2258, (
        "Iara mantém o Várzea acoplado e pede a confirmação da entrega.",
        "Pelo rádio chegam 24 nomes, um de cada vez.",
    ), 26, 31, weight=525)


def definitions():
    add("""<defs>
  <style>
    @font-face {
      font-family: Barlow;
      src: url("../fontes/BarlowCondensed/BarlowCondensed-Black.ttf") format("truetype");
      font-weight: 900;
    }
    @font-face {
      font-family: Plex;
      src: url("../fontes/IBMPlexSans/IBMPlexSans-Variable.ttf") format("truetype");
      font-weight: 100 700;
      font-stretch: 75% 100%;
    }
    @font-face {
      font-family: PlexMono;
      src: url("../fontes/IBMPlexMono/IBMPlexMono-Regular.ttf") format("truetype");
      font-weight: 400 500;
    }
    @font-face {
      font-family: PlexMono;
      src: url("../fontes/IBMPlexMono/IBMPlexMono-Bold.ttf") format("truetype");
      font-weight: 700;
    }
    text { font-family: Plex; font-kerning: normal; }
    .display { font-family: Barlow, Plex; }
    .mono { font-family: PlexMono, Plex; }
  </style>
  <linearGradient id="space-light" x2="1" y2="0.36">
    <stop offset="0" stop-color="#1a3040"/>
    <stop offset="0.68" stop-color="#112031"/>
    <stop offset="1" stop-color="#101d2b"/>
  </linearGradient>
  <pattern id="space-grid" width="54" height="54" patternUnits="userSpaceOnUse">
    <path d="M54 0H0V54" fill="none" stroke="#94acb1" opacity="0.20" stroke-width="0.65"/>
    <path d="M0 3V0H3" fill="none" stroke="#94acb1" opacity="0.30" stroke-width="0.9"/>
  </pattern>
  <pattern id="reserve" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(36)">
    <rect width="7" height="7" fill="#e9e9d6"/>
    <line y2="7" stroke="#7b8464" stroke-width="1.6"/>
  </pattern>
""")
    add('<pattern id="paper-grain" width="140" height="140" patternUnits="userSpaceOnUse">')
    rng = random.Random(2186)
    for _ in range(360):
        circle(rng.uniform(0, 140), rng.uniform(0, 140), rng.uniform(0.12, 0.52),
               INK, opacity=round(rng.uniform(0.04, 0.14), 3))
    add("</pattern></defs>")


def main():
    mission = Mission()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" xml:lang="pt-BR" width="4950" height="7000" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="titulo descricao">')
    add('<title id="titulo">O resgate veio por baixo</title>')
    add('<desc id="descricao">Em Ceres, o rebocador Várzea troca uma órbita circular por uma elipse '
        'mais baixa para socorrer 24 pessoas. O mapa orbital mostra a manobra. '
        'Um gráfico de CO₂ mostra a margem até o limite e o efeito do lavador ligado ao abrigo.</desc>')
    definitions()
    masthead()
    orbit_map(mission)
    clock_chart(mission)
    fuel_story(mission)
    ending(mission)
    add("</svg>")
    target = Path(__file__).resolve().parents[1] / "poster.svg"
    target.write_text("\n".join(parts) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
