"""Figuras do relatório N3 (F1 linha do tempo, F2 fluxo, F3 placar, F4 custo × nota, F5 concordância), a partir dos dados travados.

Fonte única: `placar.json` da desblindagem (notas, IC da T1, τ da E6) e a tabela de custo de `relatorio/material.md` §9
(transcrita abaixo, conferida contra `relatorio/custo-total.md`). Paleta: 3 casas nos slots 1–3 da paleta de
referência da skill dataviz (validada all-pairs, light: CVD ΔE 12,6; contraste < 3:1 em laranja e água → todo ponto
leva rótulo direto). Modelo dentro da casa: marcador cheio × vazado (codificação secundária).

Saída: relatorio/n3/figuras/F1-linha-do-tempo, F2-fluxo, F3-placar.{svg,png}, F4-custo-nota.{svg,png}, F5-posteres.jpg, F6-concordancia.{svg,png}.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "relatorio/n3/figuras"
PLACAR = Path("/srv/triatlo/julgamentos/desblindagem/placar.json")

TXT, TXT2, GRADE, SUP = "#191919", "#666666", "#e6e6e6", "#ffffff"
CASA = {"Anthropic": "#257de0", "OpenAI": "#f47230", "Google": "#00b894"}
BRACO = {  # braço: (modelo, casa, marcador cheio?)
    "A": ("Fable", "Anthropic", True), "B": ("Opus", "Anthropic", False),
    "C": ("Astra", "OpenAI", True), "D": ("Sol", "OpenAI", False),
    "E": ("Carbon", "Google", True), "F": ("Neon", "Google", False),
}
CUSTO = {  # US$ por tarefa, peças do placar (material.md §9)
    "A": (66.10, 22.70, 5.73), "B": (23.36, 7.80, 3.03), "C": (10.35, 2.37, 1.21),
    "D": (2.21, 0.95, 0.46), "E": (24.52, 4.50, 3.04), "F": (8.89, 7.63, 1.82),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TXT, "axes.labelcolor": TXT2,
    "axes.edgecolor": GRADE, "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False,
    "axes.spines.right": False, "svg.fonttype": "none", "figure.facecolor": SUP, "axes.facecolor": SUP,
})


def br(x: float, d: int = 1) -> str:
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:.{d}f}".replace(".", ",").replace("-", "−")


def ponto(ax, x, y, b, s=70):
    _, casa, cheio = BRACO[b]
    c = CASA[casa]
    ax.scatter([x], [y], s=s, marker="o", facecolor=c if cheio else SUP, edgecolor=c, linewidth=2,
               zorder=3)


def legenda_casas(fig, y=0.005):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", markersize=8, markerfacecolor=CASA[k], markeredgecolor=CASA[k],
                label=k) for k in CASA]
    h += [Line2D([], [], marker="o", ls="", markersize=8, markerfacecolor=SUP, markeredgecolor=TXT2,
                 markeredgewidth=2, label="vazado = 2º modelo da mesma empresa")]
    fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, y))


def salvar(fig, nome):
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("svg", "png"):
        fig.savefig(OUT / f"{nome}.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)


def afastar(ys, gap):
    """Posições de rótulo: as mais próximas de `ys` (ordem decrescente) com distância mínima `gap`."""
    blocos = []
    for y in ys:
        blocos.append([y, 1])
        while len(blocos) > 1:
            (c1, n1), (c2, n2) = blocos[-2:]
            if c1 - c2 >= gap * (n1 + n2) / 2:
                break
            # funde os dois blocos e recentra na média das posições desejadas
            blocos[-2:] = [[(c1 * n1 + c2 * n2) / (n1 + n2), n1 + n2]]
    out = []
    for c, n in blocos:
        out += [c + gap * ((n - 1) / 2 - k) for k in range(n)]
    return out


def f3(p):
    """Inclinação: minha nota → média dos juízes-modelo, uma linha por modelo, cor = empresa. O código tem nota única."""
    from matplotlib.lines import Line2D
    from custo_eficiencia import notas as notas_por_fonte
    N = notas_por_fonte()
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.4), sharey=True)
    for ax, q, pr, titulo in ((axs[0], "Q2", "t2", "Pôster: o mesmo vencedor"),
                              (axs[1], "Q3", "t3", "Aula: o meu 1º lugar fica em último")):
        eu, llm = p[q], N[pr]["média juízes-modelo"]
        for x in (0, 1):
            ax.plot([x, x], [34, 99], color=GRADE, lw=1, zorder=0)
        for b in BRACO:
            c = CASA[BRACO[b][1]]
            ax.plot([0, 1], [eu[b], llm[b]], color=c, lw=2, zorder=2, solid_capstyle="round")
            ax.scatter([0, 1], [eu[b], llm[b]], s=42, color=c, edgecolor=SUP, linewidth=1, zorder=3)
        for x, nota, ha, dx in ((0, eu, "right", -0.06), (1, llm, "left", 0.06)):
            ordem = sorted(BRACO, key=lambda b: -nota[b])
            for k, (b, y) in enumerate(zip(ordem, afastar([nota[b] for b in ordem], 2.35))):
                nome = BRACO[b][0]
                ax.text(x + dx, y, f"{nome}  {br(nota[b])}" if x == 0 else f"{br(nota[b])}  {nome}", ha=ha, va="center",
                        fontsize=10, color=TXT, fontweight="bold" if k == 0 else "normal")
        ax.text(0, 101.5, "minha nota", ha="center", va="bottom", fontsize=9.5, color=TXT2)
        ax.text(1, 101.5, "média dos três\njuízes-modelo", ha="center", va="bottom", fontsize=9.5, color=TXT2)
        ax.set_title(titulo, fontsize=11.5, fontweight="bold", pad=42)
        ax.set_xlim(-0.48, 1.48); ax.set_ylim(34, 100); ax.axis("off")
    h = [Line2D([], [], color=CASA[k], lw=2, marker="o", markersize=7, label=k) for k in CASA]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.subplots_adjust(bottom=0.08, top=0.85, wspace=0.22)
    salvar(fig, "F3-placar")


def pareto(xs):
    """xs: [(custo, nota, braço)] → braços na fronteira (ninguém mais barato E melhor)."""
    fr, melhor = [], -1
    for c, n, b in sorted(xs):
        if n > melhor:
            fr.append((c, n, b)); melhor = n
    return fr


def f4(p):
    """Custo × nota. Mesma escala de nota nos três painéis; custo linear, com escala própria. Cor = vale o preço?"""
    from matplotlib.lines import Line2D
    VALE, FORA = "#257de0", "#a8a8a8"
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
    paineis = (("Q1", "Código: o melhor custa\num sexto do mais caro", 84, [0, 20, 40, 60]),
               ("Q2", "Pôster: o melhor\né o mais caro", 29, [0, 5, 10, 15, 20]),
               ("Q3", "Aula: o melhor custa\num terço do mais caro", 7.4, [0, 1, 2, 3, 4, 5]))
    # deslocamento do rótulo (pontos tipográficos) onde o padrão, à direita, colidiria
    desl = {("Q1", "F"): (0, -15, "center"), ("Q1", "C"): (0, 9, "center"), ("Q1", "B"): (0, 9, "center"),
            ("Q1", "E"): (0, -15, "center"), ("Q1", "D"): (0, 9, "center"),
            ("Q2", "E"): (0, 9, "center"), ("Q3", "D"): (0, -15, "center")}
    for k, (ax, (q, titulo, xmax, marcas)) in enumerate(zip(axs, paineis)):
        xs = [(CUSTO[b][k], p[q][b], b) for b in BRACO]
        fr = {b for _, _, b in pareto(xs)}
        lider, caro = max(xs, key=lambda t: t[1]), max(xs)
        razao = caro[0] / lider[0]   # os títulos afirmam 1/6, 1 e 1/3
        assert round(razao) == (6, 1, 3)[k], (q, razao)
        for c, n, b in xs:
            ax.scatter([c], [n], s=64, color=VALE if b in fr else FORA, edgecolor=SUP, linewidth=1.5, zorder=3)
            dx, dy, ha = desl.get((q, b), (8, 0, "left"))
            ax.annotate(BRACO[b][0], (c, n), xytext=(dx, dy), textcoords="offset points", fontsize=10, ha=ha,
                        va="center" if dy == 0 else "baseline", color=TXT, fontweight="bold" if b == lider[2] else "normal")
        ax.set_xlim(-0.05 * xmax, xmax); ax.set_xticks(marcas); ax.set_ylim(30, 100); ax.set_yticks([40, 60, 80, 100])
        ax.set_xlabel("custo (US$)"); ax.set_title(titulo, loc="left", fontsize=11.5, fontweight="bold", pad=12)
        ax.tick_params(length=0); ax.spines["left"].set_visible(False)
        ax.grid(axis="y", color=GRADE, lw=0.8); ax.set_axisbelow(True)
    axs[0].set_ylabel("nota (0 a 100)")
    h = [Line2D([], [], marker="o", ls="", markersize=9, color=c, label=t) for c, t in
         ((VALE, "nenhum outro é mais barato e melhor"), (FORA, "existe outro mais barato e melhor"))]
    fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.subplots_adjust(bottom=0.22, wspace=0.12)
    salvar(fig, "F4-custo-nota")


def pares(p: str) -> dict:
    """Para cada dupla de leitores: (mesma ordem, empate, ordem contrária) nos 15 pares de peças. Notas brutas."""
    import itertools
    import sys
    sys.path.insert(0, str(REPO / "analise"))
    from custo_eficiencia import notas
    br_, _ = notas()["_bruta"][p]
    out = {}
    for a, b in itertools.combinations(("iuri", "opus", "neon", "sol"), 2):
        s_ = [(br_[a][m] - br_[a][n]) * (br_[b][m] - br_[b][n]) for m, n in itertools.combinations(br_["iuri"], 2)]
        out[a, b] = (sum(x > 0 for x in s_), sum(x == 0 for x in s_), sum(x < 0 for x in s_))
    return out


def f6():
    linhas = [("opus", "neon", "Opus e Neon"), ("opus", "sol", "Opus e Sol"), ("neon", "sol", "Neon e Sol"),
              ("iuri", "opus", "eu e Opus"), ("iuri", "neon", "eu e Neon"), ("iuri", "sol", "eu e Sol")]
    ys = [0, 1, 2, 3.6, 4.6, 5.6]
    cores = ("#257de0", "#dcdcdc", "#ec4647")
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.1), sharey=True)
    titulos = ("Pôster: os juízes concordam\nmais entre si do que comigo", "Aula: só Opus e Neon concordam,\ne o Sol inverte a minha ordem")
    for ax, p, tit in zip(axs, ("t2", "t3"), titulos):
        P_ = pares(p)
        for y, (a, b, _) in zip(ys, linhas):
            x0 = 0
            for n, cor, ink in zip(P_[a, b], cores, (SUP, TXT, SUP)):
                if n:
                    ax.barh(y, n, left=x0, height=0.72, color=cor, edgecolor=SUP, linewidth=2)
                    ax.text(x0 + n / 2, y, str(n), ha="center", va="center", color=ink, fontsize=10, fontweight="bold")
                x0 += n
            assert x0 == 15
        ax.set_yticks(ys); ax.set_yticklabels([x[2] for x in linhas], color=TXT, fontsize=10.5)
        ax.set_ylim(6.15, -0.6); ax.set_xlim(0, 15); ax.set_xticks([])
        ax.tick_params(length=0); [k.set_visible(False) for k in ax.spines.values()]
        ax.set_title(tit, loc="left", fontsize=11.5, fontweight="bold", pad=10)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=c, label=t) for c, t in zip(cores, ("mesma ordem", "empate em um dos dois", "ordem contrária"))],
               loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.04), fontsize=10)
    fig.subplots_adjust(bottom=0.1, wspace=0.08)
    salvar(fig, "F6-concordancia")


def f5_posteres():
    """Galeria dos seis pôsteres (render oficial), arranjados para que as duas linhas tenham a mesma largura."""
    from PIL import Image, ImageDraw, ImageFont
    from matplotlib import font_manager
    Image.MAX_IMAGE_PIXELS = None
    base = Path("/srv/triatlo/cego/t2/iuri")
    linhas = [[("03-47PX", "Fable"), ("01-RADC", "Neon"), ("06-7NVH", "Opus")],
              [("02-C3RW", "Carbon"), ("04-TVTY", "Sol"), ("05-UK9M", "Astra")]]
    alt, vao, rot = 1000, 40, 70
    fonte = ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans", weight="bold")), 40)
    blocos = [[(n, Image.open(base / d / "peca.png").convert("RGB")) for d, n in lin] for lin in linhas]
    blocos = [[(n, im.resize((round(im.width * alt / im.height), alt), Image.LANCZOS)) for n, im in lin] for lin in blocos]
    larg = max(sum(im.width for _, im in lin) + vao * (len(lin) - 1) for lin in blocos)
    tela = Image.new("RGB", (larg, 2 * (alt + rot) + vao), SUP)
    d = ImageDraw.Draw(tela)
    for k, lin in enumerate(blocos):
        x, y = 0, k * (alt + rot + vao)
        for n, im in lin:
            d.text((x, y + 6), n, font=fonte, fill=TXT)
            tela.paste(im, (x, y + rot))
            x += im.width + vao
    tela.save(OUT / "F5-posteres.jpg", quality=88, optimize=True)


def caixa(ax, x, y, w, h, txt, cor=SUP, borda="#bdbdbd", peso="normal", fs=9.5):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                                facecolor=cor, edgecolor=borda, lw=1.2, zorder=2))
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, fontweight=peso, linespacing=1.35, zorder=3)


def seta(ax, p, q):
    ax.annotate("", q, p, arrowprops={"arrowstyle": "-|>", "color": TXT2, "lw": 1.2, "shrinkA": 0, "shrinkB": 0})


def f2():
    """Fluxo. 63 = 7 braços × (3 T1 + 3 T2 + 3 T3); 23 cancelados, 7 extras: `escopo-d5.json`; 3 do P: D7."""
    esc = json.loads((REPO / "escopo-d5.json").read_text())
    placar = sum(len(v) for k, v in esc["escopo"].items() if not k.startswith("P"))
    p_resto = sum(len(v) for k, v in esc["escopo"].items() if k.startswith("P"))
    canc, extra = len(esc["cancelados"]), len(esc["extras_sensibilidade"])
    assert (placar, p_resto, canc, extra) == (30, 3, 23, 7) and placar + p_resto + canc + extra == 63
    fig, ax = plt.subplots(figsize=(9.2, 6.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 76); ax.axis("off")
    caixa(ax, 34, 70, 52, 9, "63 execuções planejadas\n7 competidores × 3 tarefas × 3 execuções")
    seta(ax, (34, 65.5), (34, 52.5))
    seta(ax, (34, 59), (64, 59))
    caixa(ax, 81, 59, 34, 11, "26 não realizadas\n23 canceladas por cota\n3 do sétimo competidor, que saiu")
    caixa(ax, 34, 48, 52, 9, "37 concluídas\nauditoria: nenhum uso de web ou gerador de imagem")
    seta(ax, (34, 43.5), (34, 33))
    seta(ax, (34, 38.5), (64, 38.5))
    caixa(ax, 81, 38.5, 34, 8, "7 réplicas extras\nsó para medir ruído")
    caixa(ax, 34, 28.5, 52, 9, "30 no placar, seis competidores\nnenhuma desclassificada", cor="#efefef", peso="bold")
    for x, t in ((15, "Código\n18 revisões\n(6 × 3 repositórios)\n3 juízes-modelo"),
                 (48, "Pôster\n6 pôsteres\njulgados por mim\nàs cegas"),
                 (81, "Aula\n6 aulas\njulgadas por mim\nàs cegas")):
        caixa(ax, x, 8, 28, 14, t)
    ax.plot([34, 34], [24, 19.5], color=TXT2, lw=1.2); ax.plot([15, 81], [19.5, 19.5], color=TXT2, lw=1.2)
    for x in (15, 48, 81):
        seta(ax, (x, 19.5), (x, 15))
    salvar(fig, "F2-fluxo")


def f1():
    """Linha do tempo: o que estava travado quando a chave abriu. Horários: travas (`analise/travas`), tag, backups."""
    from datetime import datetime as D
    import matplotlib.dates as md
    def t(d, h, m=0):
        return D(2026, 11 if d == 30 else 12, d, h, m)
    fig, ax = plt.subplots(figsize=(12, 3.7))
    chave = t(14, 18, 1)
    ax.axvspan(chave, t(16, 20), color="#efefef", zorder=0)
    ax.axvline(chave, color=TXT, lw=1.5, zorder=1)
    ax.text(t(14, 14), 3.62, "chave aberta\n14/12, 18h01", ha="right", va="bottom", fontsize=9, fontweight="bold")
    ax.plot([t(30, 19, 37), t(1, 18, 25)], [3, 3], color=TXT2, lw=7, solid_capstyle="round", zorder=2)
    ax.text(t(1, 23), 3, "30 execuções do placar, até 01/12", va="center", fontsize=9)
    ax.scatter([t(30, 19, 37)], [3], s=80, marker="D", color=TXT, zorder=4)
    ax.text(t(30, 19, 37), 3.62, "registro\n30/11, 19h37", ha="center", va="bottom", fontsize=9, fontweight="bold")
    az = CASA["Anthropic"]
    for x, y, txt, ha, dy in ((t(2, 8, 58), 2, "código, Opus", "center", .27), (t(3, 21, 47), 2, "código, Sol", "center", -.42),
                              (t(4, 20, 8), 2, "pôsteres e aulas, Opus e Sol", "left", .27),
                              (t(14, 13, 34), 2, "código, Neon", "right", .27),
                              (t(12, 6, 47), 1, "pôsteres", "center", .27), (t(13, 11, 10), 1, "aulas", "center", .27)):
        ax.scatter([x], [y], s=80, color=az, zorder=3)
        ax.text(x, y + dy, txt, ha=ha, fontsize=9)
    ax.scatter([t(14, 23, 5)], [2], s=80, facecolor=SUP, edgecolor=az, lw=2, zorder=3)
    ax.text(t(15, 2), 1.58, "pôsteres e\naulas, Neon\n(exploratório)", ha="left", va="center", fontsize=9)
    ax.set_yticks([3, 2, 1]); ax.set_yticklabels(["execução", "notas dos\njuízes-modelo", "minhas notas"], color=TXT)
    ax.set_ylim(0.5, 4.3); ax.set_xlim(t(30, 4), t(16, 20))
    ax.xaxis.set_major_locator(md.DayLocator(interval=2)); ax.xaxis.set_major_formatter(md.DateFormatter("%d/%m"))
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    fig.text(0.5, -0.03, "ponto = notas travadas por hash ou fechadas na página; vazado = depois da chave",
             ha="center", fontsize=9, color=TXT2)
    salvar(fig, "F1-linha-do-tempo")


if __name__ == "__main__":
    p = json.loads(PLACAR.read_text())
    p["Q1"] = p["t1"]["combinado"]["Q1"] if "Q1" not in p else p["Q1"]
    f1(); f2(); f3(p); f4(p); f5_posteres(); f6()
    print("ok:", sorted(x.name for x in OUT.iterdir()))
