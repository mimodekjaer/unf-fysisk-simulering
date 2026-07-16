"""
diagrammer.py  —  Fysik Camp 2026, emnet "Fysisk Simulering"
============================================================

Forklarende **skematiske tegninger** af systemerne i opgaverne. Det er IKKE plots af
simuleringsresultater -- det er billeder, der forklarer, hvad systemet går ud på, før
eleven overhovedet kører noget.

Filen bruges kun, når notebookene *bygges* (se ``byg_notebooks.py``). Tegningerne bliver
lagt ind i notebookene som billeder, så eleverne aldrig behøver køre denne fil.

Kør ``python diagrammer.py`` for at gemme alle diagrammer som PNG i ``../billeder/``
og lave en samlet montage til gennemsyn.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch, Circle, Rectangle,
                                Wedge, Ellipse, RegularPolygon)

# ---- husets farver (de samme som i simulering.py) ----
BLAA = "#4C72B0"
ROED = "#C44E52"
GROEN = "#55A868"
ORANGE = "#DD8452"
LILLA = "#8172B2"
GRAA = "#BBBBBB"
BLAEK = "#222222"
LYS = "#EDF1F7"

W, H = 100.0, 57.0          # lærredets koordinater (svarer til figsize 7x4)


# ========================================================================
# Små tegne-hjælpere
# ========================================================================
def _laerred():
    fig, ax = plt.subplots(figsize=(7, 4), facecolor="white")
    ax.set_facecolor("white")
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return fig, ax


def _kasse(ax, x, y, w, h, tekst, farve=BLAA, tekstfarve="white", fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.6,rounding_size=1.2",
                                facecolor=farve, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2, tekst, ha="center", va="center",
            color=tekstfarve, fontsize=fs, weight="bold", zorder=5)


def _pil(ax, p1, p2, tekst="", farve=BLAEK, rad=0.0, fs=9.5, lw=1.8, stil="-|>",
         dy=1.8, dx=0.0):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=stil, color=farve, lw=lw,
                                 mutation_scale=14, shrinkA=3, shrinkB=3,
                                 connectionstyle="arc3,rad=%g" % rad, zorder=4))
    if tekst:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx + dx, my + dy, tekst, ha="center", va="bottom",
                fontsize=fs, color=farve, zorder=6)


def _titel(ax, tekst, fs=12):
    ax.text(W / 2, H - 2, tekst, ha="center", va="top", fontsize=fs,
            weight="bold", color=BLAEK)


def _note(ax, x, y, tekst, fs=9.5, farve=BLAEK, ha="center", **kw):
    ax.text(x, y, tekst, ha=ha, va="center", fontsize=fs, color=farve, **kw)


# ========================================================================
# NOTEBOOK 1 — Differentialligninger
# ========================================================================
def euler_trappe():
    """Sand kurve mod Eulers tangent-trappe. Mellemrummet ER fejlen."""
    fig, ax = _laerred()
    _titel(ax, "Eulers metode: gå ét lille skridt ad gangen")
    x0, y0, tmax = 12, 10, 2.2
    sk = 62.0 / tmax                       # x-skala
    hs = 34.0 / (np.exp(tmax) - 1)         # y-skala, så kurven lige passer

    t = np.linspace(0, tmax, 200)
    ax.plot(x0 + t * sk, y0 + (np.exp(t) - 1) * hs, color=BLAEK, lw=2.4, zorder=3)
    ax.text(x0 + tmax * sk + 2, y0 + (np.exp(tmax) - 1) * hs, "sand\nløsning",
            fontsize=9.5, color=BLAEK, va="center")

    dt, e = tmax / 4, 1.0
    tp, ep = [0.0], [1.0]
    for _ in range(4):
        e = e + e * dt
        tp.append(tp[-1] + dt)
        ep.append(e)
    px = [x0 + a * sk for a in tp]
    py = [y0 + (b - 1) * hs for b in ep]
    for i in range(len(px) - 1):
        ax.plot([px[i], px[i + 1]], [py[i], py[i]], color=BLAA, lw=1.4, ls=":")
        ax.plot([px[i], px[i + 1]], [py[i], py[i + 1]], color=BLAA, lw=2.4)
    ax.plot(px, py, "o", color=BLAA, ms=6, zorder=5)
    ax.text(px[1] + 2, py[1] + 6, "hældningen her\nbruges hele skridtet",
            fontsize=9, color=BLAA)

    sandt = y0 + (np.exp(tp[-1]) - 1) * hs
    ax.add_patch(FancyArrowPatch((px[-1], py[-1]), (px[-1], sandt),
                                 arrowstyle="<->", color=ROED, lw=2.2,
                                 mutation_scale=13, zorder=6))
    ax.text(px[-1] - 4, (sandt + py[-1]) / 2, "fejl", color=ROED,
            fontsize=11, weight="bold", va="center", ha="right")
    _note(ax, 50, 4, "Mindre $\\Delta t$  →  mindre fejl  →  flere beregninger",
          fs=10, farve=BLAEK)
    return fig


def tre_motorer():
    """Euler bruger 1 hældning, RK4 kombinerer 4."""
    fig, ax = _laerred()
    _titel(ax, "Samme ligning, tre motorer")
    for i, (navn, n, farve, tekst) in enumerate([
            ("Euler", 1, ROED, "1 hældning\ni starten"),
            ("RK4", 4, BLAA, "4 hældninger\nkombineret"),
            ("RK45", 6, GROEN, "6 hældninger\n+ vælger selv $\\Delta t$")]):
        cx = 18 + i * 32
        t = np.linspace(0, 1, 60)
        ax.plot(cx - 10 + t * 20, 22 + 8 * t ** 2, color=GRAA, lw=1.6, zorder=1)
        for j in range(n):
            f = j / max(n - 1, 1)
            px = cx - 10 + f * 20
            py = 22 + 8 * f ** 2
            ax.add_patch(FancyArrowPatch((px - 3, py - 1.6 * f), (px + 3, py + 1.6 * f + 1.4),
                                         arrowstyle="-|>", color=farve, lw=1.6,
                                         mutation_scale=10, zorder=3))
            ax.plot(px, py, "o", color=farve, ms=4.5, zorder=4)
        ax.text(cx, 44, navn, ha="center", fontsize=12, weight="bold", color=farve)
        ax.text(cx, 12, tekst, ha="center", fontsize=9.5, color=BLAEK)
    _note(ax, 50, 3.5, "Flere udregninger pr. skridt — men langt mindre fejl", fs=10)
    return fig


def logistisk_kasse():
    """Vækst ind, trængsel ud, S-kurve mod bæreevnen K."""
    fig, ax = _laerred()
    _titel(ax, "Logistisk vækst: væksten bremses af trængsel")
    _kasse(ax, 10, 26, 24, 14, "$x$ bakterier", GROEN, fs=12)
    _pil(ax, (2, 33), (9, 33), "$r\\,x$", GROEN, fs=11, dy=2.5)
    _note(ax, 5.5, 26, "vækst", fs=9, farve=GROEN)
    _pil(ax, (35, 33), (44, 33), "$r\\,x^2/K$", ROED, fs=11, dy=2.5)
    _note(ax, 40, 26, "trængsel", fs=9, farve=ROED)

    t = np.linspace(0, 6, 200)
    K = 14.0
    s = K / (1 + 12 * np.exp(-1.3 * t))
    ax.plot(56 + t * 6.5, 16 + s, color=BLAA, lw=2.4)
    ax.axhline(16 + K, xmin=0.55, xmax=0.98, color=BLAEK, ls=":", lw=1.4)
    ax.text(97, 16 + K + 2.5, "bæreevne $K$", ha="right", fontsize=10, color=BLAEK)
    _note(ax, 76, 8, "S-kurve", fs=10, farve=BLAA)
    _note(ax, 50, 48, "$\\dfrac{dx}{dt} = r\\,x\\left(1-\\dfrac{x}{K}\\right)$", fs=13)
    return fig


def henfald_kerner():
    """Halveringstid: halvdelen af prikkerne henfalder for hver periode."""
    fig, ax = _laerred()
    _titel(ax, "Henfald: hver kerne har samme chance — hele tiden")
    rng = np.random.default_rng(3)
    gx, gy = np.meshgrid(np.arange(6), np.arange(6))
    gx, gy = gx.ravel(), gy.ravel()
    lever = np.ones(36, bool)
    for k in range(4):
        x0 = 6 + k * 24
        doede = np.flatnonzero(lever)
        if k > 0:
            drab = rng.choice(doede, size=len(doede) // 2, replace=False)
            lever[drab] = False
        ax.scatter(x0 + gx * 3.0, 16 + gy * 3.0, s=42,
                   c=[BLAA if l else LYS for l in lever],
                   edgecolors=[BLAEK if l else GRAA for l in lever], linewidths=0.6)
        ax.text(x0 + 7.5, 40, "$t = %d\\cdot T_{1/2}$" % k, ha="center", fontsize=10)
        ax.text(x0 + 7.5, 10, "%d tilbage" % lever.sum(), ha="center",
                fontsize=10, color=BLAA, weight="bold")
        if k < 3:
            _pil(ax, (x0 + 17, 24), (x0 + 22, 24), "", GRAA, lw=2)
    _note(ax, 50, 3, "$\\dfrac{dN}{dt} = -\\lambda N$   →   $N(t) = N_0 e^{-\\lambda t}$", fs=12)
    return fig


def sir_kasser():
    """S -> I -> R med raterne på pilene. Genbruges på tværs af opgaverne."""
    fig, ax = _laerred()
    _titel(ax, "SIR: befolkningen deles i tre grupper")
    _kasse(ax, 6, 25, 22, 15, "S\nraske", BLAA, fs=12)
    _kasse(ax, 39, 25, 22, 15, "I\nsyge", ROED, fs=12)
    _kasse(ax, 72, 25, 22, 15, "R\nimmune", GRAA, tekstfarve=BLAEK, fs=12)
    _pil(ax, (29, 32.5), (38, 32.5), "$\\beta\\,S I/N$", BLAEK, fs=11, dy=2.5)
    _pil(ax, (62, 32.5), (71, 32.5), "$\\gamma\\, I$", BLAEK, fs=11, dy=2.5)
    _note(ax, 33.5, 21, "smitte", fs=9, farve=BLAEK)
    _note(ax, 66.5, 21, "helbredelse", fs=9, farve=BLAEK)
    _note(ax, 50, 12,
          "Smittetallet  $R_0 = \\beta/\\gamma$  =  hvor mange én syg når at smitte",
          fs=11)
    _note(ax, 50, 5, "$R_0 > 1$: epidemien vokser        $R_0 < 1$: den dør ud",
          fs=10, farve=BLAEK)
    return fig


def lotka_ring():
    """Harer og ræve i evig cyklus."""
    fig, ax = _laerred()
    _titel(ax, "Rovdyr og bytte: en evig rundtur")
    _kasse(ax, 14, 31, 24, 13, "harer", GROEN, fs=12)
    _kasse(ax, 14, 8, 24, 13, "ræve", ORANGE, fs=12)
    _pil(ax, (32, 30), (32, 22), "", GROEN, lw=2.2)
    ax.text(34, 26, "flere harer\n→ flere ræve", fontsize=9, va="center", color=GROEN)
    _pil(ax, (20, 22), (20, 30), "", ROED, lw=2.2)
    ax.text(18, 26, "flere ræve\n→ færre harer", fontsize=9, va="center", ha="right",
            color=ROED)

    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(76 + 13 * np.cos(th), 26 + 11 * np.sin(th), color=BLAA, lw=2.2)
    ax.add_patch(FancyArrowPatch((76 + 13 * np.cos(0.4), 26 + 11 * np.sin(0.4)),
                                 (76 + 13 * np.cos(0.1), 26 + 11 * np.sin(0.1)),
                                 arrowstyle="-|>", color=BLAA, lw=2, mutation_scale=16))
    ax.text(76, 42, "faseplan", ha="center", fontsize=10, color=BLAA)
    ax.text(76, 10, "harer →", ha="center", fontsize=9, color=BLAEK)
    ax.text(60, 26, "ræve →", ha="center", fontsize=9, color=BLAEK, rotation=90)
    _note(ax, 50, 3, "En lukket sløjfe = systemet gentager sig selv i det uendelige", fs=10)
    return fig


def planet_spiral():
    """Euler spiraler ud; RK4 holder banen."""
    fig, ax = _laerred()
    _titel(ax, "Når metoden afgør alt: en planet i kredsløb")
    for cx, navn, farve, spiral in [(28, "Euler", ROED, True), (72, "RK4", BLAA, False)]:
        ax.plot(cx, 26, "*", color="#E8B84B", ms=22, zorder=5)
        th = np.linspace(0, 6 * np.pi, 600)
        r = 12 * (1 + (0.035 * th if spiral else 0))
        ax.plot(cx + r * np.cos(th), 26 + r * np.sin(th) * 0.85, color=farve, lw=1.9)
        ax.text(cx, 47, navn, ha="center", fontsize=13, weight="bold", color=farve)
        ax.text(cx, 6, "spiraler udad\n— energien vokser!" if spiral
                else "banen holder\n— energien bevares",
                ha="center", fontsize=9.5, color=farve)
    _note(ax, 50, 2.5, "— begge kørt med præcis SAMME $\\Delta t$ —", fs=10, farve=GRAA)
    return fig


def kanonkugle():
    """Kast med og uden luftmodstand."""
    fig, ax = _laerred()
    _titel(ax, "Kanonkuglen: hvad gør luftmodstanden?")
    ax.plot([6, 96], [12, 12], color=BLAEK, lw=2)
    t = np.linspace(0, 1, 200)
    ax.plot(6 + 84 * t, 12 + 30 * 4 * t * (1 - t), color=BLAA, lw=2.4)
    d = 6 + 60 * (1 - np.exp(-2.2 * t)) / (1 - np.exp(-2.2))
    ax.plot(d, 12 + 23 * 4 * t * (1 - t) ** 1.55, color=ROED, lw=2.4)
    ax.add_patch(Wedge((6, 12), 10, 0, 45, facecolor=LYS, edgecolor=GRAA))
    ax.text(18, 16, "vinkel", fontsize=9, color=BLAEK)
    ax.plot([56, 64], [8, 8], color=BLAA, lw=2.4)
    ax.text(66, 8, "uden luftmodstand ($k=0$)", fontsize=9.5, va="center", color=BLAA)
    ax.plot([56, 64], [4, 4], color=ROED, lw=2.4)
    ax.text(66, 4, "med luftmodstand ($k>0$)", fontsize=9.5, va="center", color=ROED)
    _note(ax, 27, 6, "Er $45^\\circ$ stadig den bedste\nvinkel, når luften bremser?",
          fs=9.5)
    return fig


def enzym_maetning():
    """E + S -> C -> E + P, og hvorfor det mætter."""
    fig, ax = _laerred()
    _titel(ax, "Enzymet griber, omdanner og slipper — og der er kun få enzymer")
    _kasse(ax, 4, 33, 17, 13, "E + S", BLAA, fs=11)
    _kasse(ax, 32, 33, 15, 13, "C", LILLA, fs=12)
    _kasse(ax, 58, 33, 18, 13, "E + P", GROEN, fs=11)
    _pil(ax, (22, 41.5), (31, 41.5), "$k_1$", BLAEK, fs=10, dy=2)
    _pil(ax, (31, 36), (22, 36), "$k_{-1}$", BLAEK, fs=10, dy=-6.5)
    _pil(ax, (48, 39.5), (57, 39.5), "$k_2$", BLAEK, fs=10, dy=2)
    _note(ax, 39, 29, "kompleks — enzymet \"holder\" molekylet", fs=8.5)

    ss = np.linspace(0, 30, 200)
    ax.plot(74 + ss * 0.76, 6 + 15 * ss / (8 + ss), color=ROED, lw=2.4)
    ax.plot([74, 97], [21.2, 21.2], color=BLAEK, ls=":", lw=1.2)
    ax.text(97, 23, "$V_{max}$", ha="right", fontsize=9.5)
    ax.text(85, 2, "substrat →", ha="center", fontsize=8.5)

    _note(ax, 33, 19, "Der er kun FÅ enzymer.", fs=10.5, farve=BLAEK)
    _note(ax, 33, 13, "Er alle optaget, kan reaktionen\nikke gå hurtigere —", fs=10,
          farve=ROED)
    _note(ax, 33, 4, "den mætter.", fs=12, farve=ROED, weight="bold")
    return fig


def centrale_dogme():
    """DNA -> mRNA -> protein, med nedbrydning."""
    fig, ax = _laerred()
    _titel(ax, "Fra gen til protein")
    xs = np.linspace(6, 20, 100)
    ax.plot(xs, 36 + 2.2 * np.sin(xs), color=BLAA, lw=2)
    ax.plot(xs, 36 - 2.2 * np.sin(xs), color=BLAA, lw=2)
    ax.text(13, 44, "DNA (genet)", ha="center", fontsize=10, color=BLAA)

    _kasse(ax, 36, 29, 18, 13, "mRNA\n$m$", ORANGE, fs=11)
    _kasse(ax, 70, 29, 20, 13, "protein\n$p$", GROEN, fs=11)
    _pil(ax, (22, 35.5), (35, 35.5), "$k_m$", BLAEK, fs=10, dy=2)
    _note(ax, 28.5, 31, "transskription", fs=8.5)
    _pil(ax, (55, 35.5), (69, 35.5), "$k_p$", BLAEK, fs=10, dy=2)
    _note(ax, 62, 31, "translation", fs=8.5)
    _pil(ax, (45, 28), (45, 17), "$d_m$", ROED, fs=10, dy=0, dx=-4)
    _pil(ax, (80, 28), (80, 17), "$d_p$", ROED, fs=10, dy=0, dx=-4)
    _note(ax, 45, 13, "nedbrydes", fs=9, farve=ROED)
    _note(ax, 80, 13, "nedbrydes", fs=9, farve=ROED)
    _note(ax, 50, 5,
          "I ligevægt laves der lige så meget, som der nedbrydes:  "
          "$m^*=k_m/d_m$,  $p^*=k_p m^*/d_p$", fs=10)
    return fig


def repressilator_ring():
    """Tre gener der slukker for hinanden i en ring."""
    fig, ax = _laerred()
    _titel(ax, "Et ur af tre gener: hver slukker for den næste")
    cx, cy, R = 50, 25, 17
    vink = [90, 210, 330]
    pos = [(cx + R * np.cos(np.deg2rad(v)), cy + R * np.sin(np.deg2rad(v))) for v in vink]
    farver = [BLAA, ROED, GROEN]
    for (px, py), f, n in zip(pos, farver, ["gen 1", "gen 2", "gen 3"]):
        ax.add_patch(Circle((px, py), 8.5, facecolor=f, edgecolor="none"))
        ax.text(px, py, n, ha="center", va="center", color="white",
                fontsize=10.5, weight="bold")
    # T-formede hæmnings-pile (⊣), ikke almindelige pile
    for i in range(3):
        p1, p2 = np.array(pos[i]), np.array(pos[(i + 1) % 3])
        d = p2 - p1
        d = d / np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        a = p1 + d * 9.5 + n * 3.5
        b = p2 - d * 11.5 + n * 3.5
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-", color=BLAEK, lw=2.2,
                                     connectionstyle="arc3,rad=0.18"))
        # T-bjælken for enden
        ax.plot([b[0] - n[0] * 2.6, b[0] + n[0] * 2.6],
                [b[1] - n[1] * 2.6, b[1] + n[1] * 2.6], color=BLAEK, lw=2.8)
    ax.plot([8, 13], [48, 48], color=BLAEK, lw=2.2)
    ax.plot([13, 13], [46, 50], color=BLAEK, lw=2.8)
    ax.text(15, 48, "= slukker for", fontsize=9.5, va="center")
    _note(ax, 50, 5,
          "Ingen af dem kan falde til ro  →  systemet svinger.  Det er et ur.", fs=10.5)
    return fig


def alt_eller_intet():
    """Lille puf: intet. Stort puf: fuldt spike — altid samme størrelse."""
    fig, ax = _laerred()
    _titel(ax, "Neuronen: alt eller intet")
    t = np.linspace(0, 1, 300)
    for i, (navn, spiker, farve) in enumerate([
            ("lille puf", False, BLAA), ("lidt større puf", False, LILLA),
            ("over tærsklen!", True, ROED)]):
        x0 = 8 + i * 31
        ax.plot([x0, x0 + 24], [16, 16], color=GRAA, lw=1, ls=":")
        ax.plot([x0, x0 + 24], [34, 34], color=BLAEK, lw=1.2, ls="--")
        if i == 0:
            ax.text(x0 - 1, 35.5, "tærskel", fontsize=8.5, color=BLAEK)
        if spiker:
            v = 16 + 26 * np.exp(-((t - 0.25) / 0.055) ** 2) - 5 * np.exp(-((t - 0.42) / 0.12) ** 2)
        else:
            h = 8 + i * 5
            v = 16 + h * np.exp(-((t - 0.25) / 0.09) ** 2)
        ax.plot(x0 + t * 24, v, color=farve, lw=2.2)
        ax.text(x0 + 12, 8, navn, ha="center", fontsize=9.5, color=farve)
        if spiker:
            ax.text(x0 + 12, 47, "FULDT SPIKE", ha="center", fontsize=10,
                    color=ROED, weight="bold")
    _note(ax, 50, 2.5,
          "Et større puf giver ikke et større spike — det giver bare ET spike.", fs=10)
    return fig


# ========================================================================
# NOTEBOOK 1 — Monte Carlo og tilfældig gang
# ========================================================================
def mc_pi():
    """Prikker i kvadrat + kvartcirkel."""
    fig, ax = _laerred()
    _titel(ax, "Beregn $\\pi$ ved at kaste prikker")
    s, x0, y0 = 36, 12, 8
    ax.add_patch(Rectangle((x0, y0), s, s, facecolor="white", edgecolor=BLAEK, lw=1.4))
    ax.add_patch(Wedge((x0, y0), s, 0, 90, facecolor=LYS, edgecolor=BLAA, lw=2))
    rng = np.random.default_rng(2)
    p = rng.random((160, 2))
    inde = p[:, 0] ** 2 + p[:, 1] ** 2 < 1
    ax.scatter(x0 + p[inde, 0] * s, y0 + p[inde, 1] * s, s=9, color=BLAA, zorder=3)
    ax.scatter(x0 + p[~inde, 0] * s, y0 + p[~inde, 1] * s, s=9, color=ROED, zorder=3)
    _note(ax, 62, 36, "Kvartcirklen fylder\n$\\pi/4$ af kvadratet.", fs=10.5, ha="left")
    _note(ax, 62, 24, "$\\pi \\approx 4\\cdot\\dfrac{\\text{prikker inde}}"
                      "{\\text{prikker i alt}}$", fs=13, ha="left")
    _note(ax, 62, 11, "Fejlen falder som $1/\\sqrt{N}$:\n100× flere kast\n"
                      "→ kun 10× bedre.", fs=9.5, ha="left", farve=ROED)
    return fig


def gang_1d():
    """+1/-1 med p=1/2, tre eksempelbaner."""
    fig, ax = _laerred()
    _titel(ax, "Den tilfældige gang: plat eller krone, igen og igen")
    ax.plot([8, 92], [42, 42], color=BLAEK, lw=1.6)
    for k in range(-4, 5):
        ax.plot([50 + k * 9, 50 + k * 9], [41, 43], color=BLAEK, lw=1.2)
    ax.plot(50, 42, "o", color=BLAEK, ms=8)
    _pil(ax, (50, 47), (59, 47), "$+1$   (krone, 50 %)", GROEN, fs=9.5, dy=1.2)
    _pil(ax, (50, 37), (41, 37), "$-1$   (plat, 50 %)", ROED, fs=9.5, dy=-5.5)

    rng = np.random.default_rng(5)
    for i, f in enumerate([BLAA, LILLA, ORANGE]):
        s = np.concatenate([[0], np.cumsum(rng.choice([-1, 1], 26))])
        ax.step(8 + np.arange(27) * 3.1, 18 + s * 1.5, where="post", color=f, lw=1.5)
    _note(ax, 50, 5,
          "Gennemsnittet er 0 — men den typiske afstand vokser som $\\sqrt{N}$, "
          "ikke som $N$.", fs=10.5)
    return fig


def gang_2d3d():
    """2D vender altid hjem, 3D kun 34 %."""
    fig, ax = _laerred()
    _titel(ax, "Finder du hjem igen? 2D mod 3D")
    rng = np.random.default_rng(11)
    for cx, navn, andel, farve in [(26, "2D — i planen", "100 %", BLAA),
                                   (74, "3D — i rummet", "ca. 34 %", ROED)]:
        p = np.zeros((260, 2))
        p[1:] = np.cumsum(rng.normal(0, 1, (259, 2)), axis=0)
        p = p / np.abs(p).max() * 15
        ax.plot(cx + p[:, 0], 27 + p[:, 1] * 0.8, color=farve, lw=0.8)
        ax.plot(cx, 27, "o", color=GROEN, ms=9, zorder=4)
        ax.text(cx, 46, navn, ha="center", fontsize=11, weight="bold", color=farve)
        ax.text(cx, 8, "vender hjem: %s" % andel, ha="center", fontsize=10.5,
                color=farve, weight="bold")
    _note(ax, 50, 2.5, "I rummet er der simpelthen for mange steder at fare vild.", fs=10)
    return fig


def ruin_stige():
    """Gambler's ruin: stige med to absorberende vægge."""
    fig, ax = _laerred()
    _titel(ax, "Gambler's ruin: en tilfældig gang med to vægge")
    ax.plot([12, 88], [28, 28], color=BLAEK, lw=1.6)
    for k in range(0, 21, 5):
        x = 12 + k * 3.8
        ax.plot([x, x], [26.5, 29.5], color=BLAEK, lw=1.2)
        ax.text(x, 23, "%d" % k, ha="center", fontsize=9)
    ax.add_patch(Rectangle((10, 20), 2, 16, facecolor=ROED, edgecolor="none"))
    ax.add_patch(Rectangle((88, 20), 2, 16, facecolor=GROEN, edgecolor="none"))
    ax.text(11, 40, "RUIN", ha="center", fontsize=10, color=ROED, weight="bold")
    ax.text(89, 40, "MÅL", ha="center", fontsize=10, color=GROEN, weight="bold")
    ax.plot(50, 28, "o", color=BLAA, ms=13, zorder=5)
    ax.text(50, 17, "spilleren\nstarter med 10 kr", ha="center", fontsize=9.5, color=BLAA)
    _pil(ax, (52, 33), (60, 33), "vinder 1 kr", GROEN, fs=9, dy=1)
    _pil(ax, (48, 33), (40, 33), "taber 1 kr", ROED, fs=9, dy=1)
    _note(ax, 50, 8, "Chancen for at nå målet er $10/20 = 50\\,\\%$ i et fair spil.", fs=10.5)
    _note(ax, 50, 3, "Ved 49 % vinderchance pr. spil styrter den — det er casinoets forretning.",
          fs=9.5, farve=ROED)
    return fig


def polymer_gang():
    """DNA som en tilfældig gang i 3D."""
    fig, ax = _laerred()
    _titel(ax, "Et langt molekyle (fx DNA) er en tilfældig gang")
    rng = np.random.default_rng(2)
    a = rng.random(70) * 2 * np.pi                     # hvert led: en tilfældig retning
    p = np.zeros((71, 2))
    p[1:] = np.cumsum(np.stack([np.cos(a), np.sin(a)], axis=1), axis=0)
    p -= p.mean(axis=0)                                # centrér
    p = p / np.abs(p).max() * 17                       # skalér til at fylde
    ax.plot(32 + p[:, 0], 27 + p[:, 1] * 0.85, color=BLAA, lw=1.6, zorder=2)
    ax.plot(32 + p[:, 0], 27 + p[:, 1] * 0.85, "o", color=BLAA, ms=3.2, zorder=3)
    ax.plot(32 + p[0, 0], 27 + p[0, 1] * 0.85, "o", color=GROEN, ms=11, zorder=5)
    ax.plot(32 + p[-1, 0], 27 + p[-1, 1] * 0.85, "o", color=ROED, ms=11, zorder=5)
    ax.add_patch(FancyArrowPatch((32 + p[0, 0], 27 + p[0, 1] * 0.85),
                                 (32 + p[-1, 0], 27 + p[-1, 1] * 0.85),
                                 arrowstyle="<->", color=BLAEK, lw=1.8, ls="--",
                                 mutation_scale=12, zorder=6))
    _note(ax, 72, 34, "Hvert led peger\nen tilfældig vej.", fs=10.5, ha="left")
    _note(ax, 72, 22, "Ende-til-ende-afstanden\nvokser som $\\sqrt{N}$ —", fs=10.5, ha="left")
    _note(ax, 72, 13, "derfor fylder DNA'et\nmeget mindre end sin\nudstrakte længde.",
          fs=10, ha="left", farve=BLAA)
    return fig


def drift_urne():
    """Wright-Fisher: træk N forældre tilfældigt, generation efter generation."""
    fig, ax = _laerred()
    _titel(ax, "Genetisk drift: hver generation trækkes tilfældigt")
    rng = np.random.default_rng(4)
    n = 12
    # en drift, der faktisk driver: 6 -> 8 -> 11 -> 12 (fikseret)
    for g, antal_A in enumerate([6, 8, 11, 12]):
        x0 = 8 + g * 24
        farver = [BLAA] * antal_A + [ORANGE] * (n - antal_A)
        rng.shuffle(farver)
        gx, gy = np.meshgrid(np.arange(4), np.arange(3))
        ax.add_patch(FancyBboxPatch((x0, 20), 16, 16,
                                    boxstyle="round,pad=0.8,rounding_size=1.5",
                                    facecolor=LYS, edgecolor=GRAA))
        ax.scatter(x0 + 2.5 + gx.ravel() * 3.7, 23 + gy.ravel() * 3.7,
                   s=60, c=farver, edgecolors=BLAEK, linewidths=0.5, zorder=3)
        ax.text(x0 + 8, 39, "generation %d" % g, ha="center", fontsize=9.5)
        ax.text(x0 + 8, 15, "%d/%d blå" % (antal_A, n), ha="center", fontsize=9.5,
                color=(GROEN if antal_A == n else BLAA), weight="bold")
        if antal_A == n:
            ax.text(x0 + 8, 10, "FIKSERET", ha="center", fontsize=9,
                    color=GROEN, weight="bold")
        if g < 3:
            _pil(ax, (x0 + 17, 28), (x0 + 23, 28), "", BLAEK, lw=2)
            ax.text(x0 + 20, 32, "træk\n$N$", ha="center", fontsize=8)
    _note(ax, 50, 5, "Ingen af varianterne er bedre — men den orange forsvandt alligevel. "
                     "Præcis som gambler's ruin.", fs=10, farve=ROED)
    return fig


# ========================================================================
# NOTEBOOK 1 — Brownske bevægelser
# ========================================================================
def brownsk_spark():
    """Vandmolekyler bombarderer en stor partikel."""
    fig, ax = _laerred()
    _titel(ax, "Brownsk bevægelse: partiklen sparkes af vandmolekyler")
    ax.add_patch(Circle((30, 29), 11, facecolor=BLAA, edgecolor="none", zorder=3))
    ax.text(30, 12, "partiklen", ha="center", va="center", color=BLAA,
            fontsize=10, weight="bold", zorder=4)
    rng = np.random.default_rng(9)
    for _ in range(22):
        a = rng.random() * 2 * np.pi
        r = 15 + rng.random() * 9
        px, py = 30 + r * np.cos(a), 29 + r * np.sin(a) * 0.9
        ax.add_patch(Circle((px, py), 1.5, facecolor=GRAA, edgecolor="none"))
        ax.add_patch(FancyArrowPatch((px, py), (30 + 12.5 * np.cos(a),
                                                29 + 12.5 * np.sin(a) * 0.9),
                                     arrowstyle="-|>", color=GRAA, lw=1,
                                     mutation_scale=8))
    ax.add_patch(FancyArrowPatch((30, 29), (44, 36), arrowstyle="-|>", color=ROED,
                                 lw=3, mutation_scale=18, zorder=6))
    ax.text(45, 38, "netto-spark\n(tilfældigt)", fontsize=9.5, color=ROED)

    t = np.linspace(0, 1, 200)
    for s, f in [(1, BLAA), (1.4, LILLA), (0.7, ORANGE)]:
        rng2 = np.random.default_rng(int(s * 100))
        w = np.cumsum(rng2.normal(0, 1, 200)) * s
        ax.plot(68 + t * 26, 29 + np.clip(w * 0.5, -16, 16), color=f, lw=1.2)
    _note(ax, 81, 48, "…og så vandrer den", fs=10)
    _note(ax, 50, 4, "$\\langle x^2 \\rangle = 2Dt$  —  den typiske afstand vokser som "
                     "$\\sqrt{t}$", fs=11.5)
    return fig


def sqrt_dt():
    """Hvorfor støjen skaleres med sqrt(dt)."""
    fig, ax = _laerred()
    _titel(ax, "Hvorfor $\\sqrt{\\Delta t}$ og ikke $\\Delta t$?")
    _note(ax, 50, 45, "Skridtet er  $\\sqrt{2D\\,\\Delta t}\\cdot \\xi$  —  "
                      "kvadratroden af tidsskridtet.", fs=12)
    for i, (dt, n, farve) in enumerate([(0.4, 5, ROED), (0.1, 20, BLAA),
                                        (0.025, 80, GROEN)]):
        y = 33 - i * 11
        rng = np.random.default_rng(3 + i)
        s = np.concatenate([[0.0], np.cumsum(rng.normal(0, np.sqrt(dt), n))])
        xs = 22 + np.arange(n + 1) * (40.0 / n)
        ax.plot(xs, y + s * 2.6, color=farve, lw=1.4, marker=("o" if n <= 20 else None),
                ms=3)
        ax.text(19, y, "$\\Delta t = %g$" % dt, ha="right", fontsize=10, color=farve,
                va="center")
        ax.text(66, y, "→  $\\langle x^2\\rangle$ ved $t=1$:  det SAMME",
                fontsize=9.5, color=farve, va="center")
    _note(ax, 50, 4,
          "Fysikken må ikke afhænge af, hvor fint vi vælger at regne. "
          "Det er hele pointen.", fs=10)
    return fig


def diffusion_sky():
    """Klokkekurven bliver bredere med tiden."""
    fig, ax = _laerred()
    _titel(ax, "Diffusion: skyen breder sig som en klokkekurve")
    x = np.linspace(-1, 1, 300)
    for i, (t, farve, navn) in enumerate([(0.06, ROED, "kort tid"),
                                          (0.2, ORANGE, "længere"),
                                          (0.55, BLAA, "endnu længere")]):
        y = np.exp(-x ** 2 / (2 * t)) / np.sqrt(2 * np.pi * t)
        ax.plot(50 + x * 42, 10 + y * 6.5, color=farve, lw=2.3)
        ax.fill_between(50 + x * 42, 10, 10 + y * 6.5, color=farve, alpha=0.12)
        ax.plot([70, 74], [40 - i * 4.5] * 2, color=farve, lw=2.3)
        ax.text(76, 40 - i * 4.5, navn, fontsize=9.5, va="center", color=farve)
    ax.plot(50, 10, "o", color=BLAEK, ms=7)
    ax.text(50, 6, "alle starter her", ha="center", fontsize=9.5)
    _note(ax, 40, 46, "Bredden vokser som $\\sqrt{2Dt}$\n— som en dråbe blæk i vand.",
          fs=10.5)
    return fig


def aktie_drift_stoej():
    """Drift + støj = geometrisk Brownsk bevægelse."""
    fig, ax = _laerred()
    _titel(ax, "Aktiekurser: en drift plus en støj")
    t = np.linspace(0, 1, 220)
    ax.plot(10 + t * 80, 14 + t * 22, color=BLAEK, lw=2.4, ls="--", zorder=5)
    ax.text(92, 36, "drift\n$\\mu S$", fontsize=10, color=BLAEK, va="center")
    rng = np.random.default_rng(6)
    for f in [BLAA, LILLA, ORANGE, GROEN, ROED]:
        w = np.cumsum(rng.normal(0, 1, 220)) * 0.55
        ax.plot(10 + t * 80, 14 + t * 22 + w, color=f, lw=1.1, alpha=0.85)
    _note(ax, 50, 47, "$dS = \\mu S\\,dt \\;+\\; \\sigma S\\,dW$", fs=13)
    _note(ax, 26, 6, "$\\mu$ = forventet afkast", fs=10, farve=BLAEK)
    _note(ax, 72, 6, "$\\sigma$ = volatilitet (risiko)", fs=10, farve=ROED)
    return fig


def ou_fjeder():
    """Ornstein-Uhlenbeck: trækkes mod en middelværdi."""
    fig, ax = _laerred()
    _titel(ax, "Ornstein-Uhlenbeck: noget der trækkes tilbage")
    ax.plot([10, 92], [26, 26], color=BLAEK, ls="--", lw=1.6)
    ax.text(94, 26, "$m$", fontsize=12, va="center")
    rng = np.random.default_rng(12)
    for f in [BLAA, LILLA, ORANGE]:
        x, xs = 14.0, []
        for _ in range(240):
            x += -1.4 * (x - 0.0) * 0.02 + rng.normal(0, 1) * 0.9
            xs.append(x)
        ax.plot(10 + np.arange(240) * 0.342, 26 + np.array(xs), color=f, lw=1.2)
    for xx in (28, 50, 72):
        _pil(ax, (xx, 38), (xx, 28.5), "", GROEN, lw=2)
        _pil(ax, (xx + 8, 14), (xx + 8, 23.5), "", GROEN, lw=2)
    _note(ax, 50, 47, "Driften $-\\theta\\,(X - m)$ peger ALTID tilbage mod $m$.", fs=11.5)
    _note(ax, 50, 5, "Temperatur, renter, mange biologiske størrelser: "
                     "de vakler om en ligevægt.", fs=10)
    return fig


def celler_smaa():
    """t = L^2 / 2D: dobbelt så stor = fire gange så lang tid."""
    fig, ax = _laerred()
    _titel(ax, "Hvorfor er celler små?")
    rng = np.random.default_rng(8)
    for cx, r, navn, tid, farve in [(20, 7, "bakterie\n1 µm", "0,05 s", GROEN),
                                    (52, 12, "stor celle\n20 µm", "20 s", ORANGE),
                                    (84, 12, "nervetråd\n1 m", "1600 ÅR!", ROED)]:
        ax.add_patch(Circle((cx, 27), r, facecolor=LYS, edgecolor=farve, lw=2.2))
        p = np.cumsum(rng.normal(0, 1, (60, 2)), axis=0)
        p -= p.mean(axis=0)
        p = p / np.abs(p).max() * (r * 0.7)
        ax.plot(cx + p[:, 0], 27 + p[:, 1], color=BLAA, lw=0.8)
        ax.text(cx, 27 + r + 4, navn, ha="center", va="bottom", fontsize=9.5)
        ax.text(cx, 27 - r - 5, tid, ha="center", va="top", fontsize=11,
                color=farve, weight="bold")
    ax.add_patch(Rectangle((71, 13), 26, 26, facecolor="none", edgecolor=ROED,
                           lw=1.2, ls=":"))
    ax.text(84, 5, "(kan ikke tegnes i skala)", ha="center", fontsize=8, color=ROED)
    _note(ax, 50, 49, "$t \\approx L^2/2D$   —   10× større  →  100× længere tid",
          fs=12)
    return fig


def neuron_stoej():
    """Under tærsklen: tavs. Med støj: fyrer alligevel."""
    fig, ax = _laerred()
    _titel(ax, "Støj kan få en tavs neuron til at fyre")
    t = np.linspace(0, 1, 400)
    TAERSKEL = 8.0
    for i, (navn, med_stoej, farve) in enumerate([("uden støj — helt tavs", False, BLAA),
                                                  ("samme strøm, MED støj", True, ROED)]):
        y = 36 - i * 22
        ax.plot([10, 88], [y + TAERSKEL] * 2, color=BLAEK, ls="--", lw=1.2)
        ax.text(89, y + TAERSKEL, "tærskel", fontsize=8.5, va="center")
        if not med_stoej:
            v = 5.0 * (1 - np.exp(-4 * t))          # lækker op mod 5 — under tærsklen
            ax.plot(10 + t * 78, y + v, color=farve, lw=2)
        else:
            # rigtig integrate-and-fire: lækker mod 5, støj, og NULSTIL ved tærsklen
            rng = np.random.default_rng(7)
            v, spor, spikes = 0.0, [], []
            for k in range(400):
                v += (5.0 - v) * 0.06 + rng.normal(0, 0.95)
                if v >= TAERSKEL:
                    spikes.append(k)
                    v = 0.0
                spor.append(v)
            ax.plot(10 + t * 78, y + np.clip(np.array(spor), -4, TAERSKEL),
                    color=farve, lw=1.1)
            for k in spikes:
                ax.plot([10 + t[k] * 78] * 2, [y + TAERSKEL, y + TAERSKEL + 5],
                        color=ROED, lw=2)
        ax.text(50, y - 7, navn, ha="center", fontsize=10, color=farve)
    _note(ax, 50, 3, "Tilfældighed gør neuronen i stand til at høre et signal, "
                     "der var for svagt.", fs=10.5)
    return fig


# ========================================================================
# NOTEBOOK 2 — Poisson og Gillespie
# ========================================================================
def poisson_tidslinje():
    """Hændelser på en tidslinje + eksponentielle ventetider."""
    fig, ax = _laerred()
    _titel(ax, "Poisson-processen: hændelser på tilfældige tidspunkter")
    rng = np.random.default_rng(1)
    t, tider = 0.0, []
    while t < 1:
        t += rng.exponential(0.09)
        if t < 1:
            tider.append(t)
    ax.plot([10, 92], [34, 34], color=BLAEK, lw=1.8)
    for x in tider:
        ax.plot([10 + x * 82] * 2, [30, 38], color=ROED, lw=2.2)
    ax.text(94, 34, "tid", fontsize=10, va="center")
    huller = np.diff([0] + tider)
    j = int(np.argmax(huller))              # markér det STØRSTE hul, så pilen er synlig
    a = 10 + ([0] + tider)[j] * 82
    b = 10 + tider[j] * 82 if j > 0 else 10 + tider[0] * 82
    a, b = 10 + ([0.0] + tider)[j] * 82, 10 + ([0.0] + tider)[j + 1] * 82
    ax.add_patch(FancyArrowPatch((a, 26), (b, 26), arrowstyle="<->", color=BLAA,
                                 lw=1.6, mutation_scale=11))
    ax.text((a + b) / 2, 21, "ventetid $\\tau$", ha="center", fontsize=9.5, color=BLAA)
    x = np.linspace(0, 1, 200)
    ax.plot(24 + x * 44, 6 + 11 * np.exp(-3.4 * x), color=BLAA, lw=2.2)
    ax.text(70, 13, "ventetiderne er\neksponential-\nfordelte", fontsize=9.5, color=BLAA)
    _note(ax, 50, 47, "Raten $\\lambda$ = antal hændelser pr. tid.  "
                      "$\\tau = -\\ln(u)/\\lambda$", fs=11.5)
    return fig


def tids_vs_haendelse():
    """Tids-drevet spilder skridt; hændelses-drevet springer."""
    fig, ax = _laerred()
    _titel(ax, "To måder at simulere de samme hændelser")
    tider = [0.17, 0.34, 0.71]
    for i, (navn, farve) in enumerate([("Tids-drevet: gå med fast $\\Delta t$", ROED),
                                       ("Hændelses-drevet: spring til næste", GROEN)]):
        y = 36 - i * 20
        ax.text(50, y + 9, navn, ha="center", fontsize=10.5, weight="bold", color=farve)
        ax.plot([12, 90], [y, y], color=BLAEK, lw=1.5)
        if i == 0:
            for k in range(27):
                x = 12 + k * 3.0
                ax.plot([x, x], [y - 1.6, y + 1.6], color=GRAA, lw=1)
            ax.text(50, y - 6, "de fleste skridt er SPILDTE (der sker intet)",
                    ha="center", fontsize=9, color=ROED)
        else:
            forrige = 12
            for x in tider:
                px = 12 + x * 78
                ax.add_patch(FancyArrowPatch((forrige, y + 1.5), (px, y + 1.5),
                                             arrowstyle="-|>", color=GROEN, lw=1.8,
                                             mutation_scale=12,
                                             connectionstyle="arc3,rad=-0.45"))
                forrige = px
            ax.text(50, y - 6, "ingen spildte skridt — meget hurtigere",
                    ha="center", fontsize=9, color=GROEN)
        for x in tider:
            ax.plot([12 + x * 78] * 2, [y - 3, y + 3], color=BLAEK, lw=2.4)
    _note(ax, 50, 3, "Tids-drevet kræver $\\lambda\\,\\Delta t < 1$ — "
                     "ellers kan der ske mere end én ting pr. skridt.", fs=9.5)
    return fig


def gillespie_flow():
    """Gillespies to spørgsmål: hvornår, og hvilken?"""
    fig, ax = _laerred()
    _titel(ax, "Gillespie: to spørgsmål, igen og igen")
    _kasse(ax, 4, 26, 25, 15, "1. HVORNÅR\nsker den næste?", BLAA, fs=10)
    _note(ax, 16.5, 21, "$\\tau = -\\ln(u)/\\sum r_i$", fs=9.5)
    _kasse(ax, 37, 26, 25, 15, "2. HVILKEN\nreaktion?", ROED, fs=10)
    _note(ax, 49.5, 21, "trækkes med\nchance $\\propto$ raten", fs=9)
    _pil(ax, (30, 33.5), (36, 33.5), "", BLAEK)
    _pil(ax, (63, 33.5), (69, 33.5), "", BLAEK)

    cx, cy = 82, 33.5
    for a1, a2, f, lab in [(0, 170, BLAA, "$r_1$"), (170, 265, ROED, "$r_2$"),
                           (265, 360, GROEN, "$r_3$")]:
        ax.add_patch(Wedge((cx, cy), 10, a1, a2, facecolor=f, edgecolor="white", lw=1.5))
        m = np.deg2rad((a1 + a2) / 2)
        ax.text(cx + 6 * np.cos(m), cy + 6 * np.sin(m), lab, ha="center", va="center",
                color="white", fontsize=9, weight="bold")
    ax.text(cx, 46, "rouletteskive", ha="center", fontsize=9.5)
    _pil(ax, (49, 25), (30, 14), "", GRAA, rad=0.3, lw=2)
    _note(ax, 40, 9, "opdatér antallene  →  og forfra igen", fs=10, farve=GRAA)
    _note(ax, 50, 3, "Det er hændelses-drevet simulering — bare med flere reaktioner.",
          fs=10)
    return fig


def faa_vs_mange():
    """Få molekyler: hakket. Mange: glat som en differentialligning."""
    fig, ax = _laerred()
    _titel(ax, "Samme kemi, to verdener")
    t = np.linspace(0, 1, 300)
    glat = 1 - np.exp(-3 * t)
    for i, (navn, n, farve) in enumerate([("20 molekyler", 20, ROED),
                                          ("5000 molekyler", 5000, BLAA)]):
        rng = np.random.default_rng(15 + i)
        x0 = 8 + i * 47
        ax.plot(x0 + t * 38, 14 + glat * 26, color=BLAEK, ls="--", lw=1.6, zorder=4)
        # støjen skalerer som 1/sqrt(N) — det er hele pointen
        hak = glat + rng.normal(0, 0.5 / np.sqrt(n), 300)
        hak = np.clip(np.round(hak * n) / n, 0.0, 1.05)
        ax.step(x0 + t * 38, 14 + hak * 26, where="post", color=farve, lw=1.3, zorder=3)
        ax.text(x0 + 19, 47, navn, ha="center", fontsize=11, weight="bold", color=farve)
        ax.text(x0 + 19, 8, ["tilfældigheden\ndominerer",
                             "glat — som en\ndifferentialligning"][i],
                ha="center", fontsize=9.5, color=farve)
    _note(ax, 50, 2, "Når antallene er små, LYVER det glatte gennemsnit.", fs=10.5,
          farve=ROED)
    return fig


def butikskoe():
    """Kunder ind med rate lambda, ud med rate mu*n."""
    fig, ax = _laerred()
    _titel(ax, "Kø i en butik — præcis samme model som kemi")
    _kasse(ax, 33, 24, 34, 17, "butikken\n$n$ kunder", BLAA, fs=12)
    _pil(ax, (8, 32.5), (32, 32.5), "$\\lambda$", GROEN, fs=13, dy=2.5)
    _note(ax, 20, 26, "kunder ind\n(Poisson)", fs=9.5, farve=GROEN)
    _pil(ax, (68, 32.5), (92, 32.5), "$\\mu \\cdot n$", ROED, fs=13, dy=2.5)
    _note(ax, 80, 26, "ekspederes\n(flere i kø\n→ hurtigere ud)", fs=9.5, farve=ROED)
    _note(ax, 50, 14, "I ligevægt:  gennemsnitligt  $\\lambda/\\mu$  kunder i butikken",
          fs=11.5)
    _note(ax, 50, 6, "Hvad sker der, hvis $\\lambda > \\mu$ — hvis der kommer folk ind "
                     "hurtigere, end de kan ekspederes?", fs=9.5, farve=ROED)
    return fig


def stoej_i_gener():
    """To celler med samme DNA ender med forskellige proteintal."""
    fig, ax = _laerred()
    _titel(ax, "To celler. Samme gen. Forskelligt resultat.")
    rng = np.random.default_rng(19)
    for i, (cx, n, farve) in enumerate([(26, 5, BLAA), (74, 14, ROED)]):
        ax.add_patch(Circle((cx, 30), 17, facecolor=LYS, edgecolor=BLAEK, lw=1.8))
        ax.add_patch(Circle((cx, 30), 5, facecolor="white", edgecolor=LILLA, lw=1.6))
        ax.text(cx, 30, "gen", ha="center", va="center", fontsize=8, color=LILLA)
        a = rng.random(n) * 2 * np.pi
        r = 8 + rng.random(n) * 6.5
        ax.scatter(cx + r * np.cos(a), 30 + r * np.sin(a), s=48, color=farve,
                   edgecolors=BLAEK, linewidths=0.5, zorder=4)
        ax.text(cx, 10, "%d proteiner" % (n * 12), ha="center", fontsize=11,
                weight="bold", color=farve)
    _note(ax, 50, 30, "≠", fs=22, farve=BLAEK, weight="bold")
    _note(ax, 50, 48, "Molekyler er HELE TAL — og der er kun få af dem.", fs=11.5)
    _note(ax, 50, 3, "Differentialligningen siger, at begge celler har præcis "
                     "det samme. Det passer ikke.", fs=10, farve=ROED)
    return fig


# ========================================================================
# NOTEBOOK 2 — Gitre og trafik
# ========================================================================
def _vejgitter(ax, y, optaget, x0=10, felt=5.4, farve=BLAEK, mrk=None):
    for i in range(len(optaget)):
        x = x0 + i * felt
        ax.add_patch(Rectangle((x, y), felt, 8, facecolor=(farve if optaget[i] else "white"),
                               edgecolor=GRAA, lw=1))
        if mrk is not None and mrk[i]:
            ax.add_patch(Rectangle((x, y), felt, 8, facecolor="none",
                                   edgecolor=ROED, lw=2.4))


def tasep_regel():
    """TASEP: hop ét felt frem, hvis der er tomt. Alpha ind, beta ud."""
    fig, ax = _laerred()
    _titel(ax, "TASEP: hop ét felt frem — hvis der er plads")
    o = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0]
    x0, felt = 15, 7.0
    _vejgitter(ax, 24, o, x0=x0, felt=felt)
    _pil(ax, (3, 28), (13, 28), "$\\alpha$", GROEN, fs=12, dy=2)
    _note(ax, 8, 20, "ind", fs=9, farve=GROEN)
    _pil(ax, (86, 28), (96, 28), "$\\beta$", ROED, fs=12, dy=2)
    _note(ax, 91, 20, "ud", fs=9, farve=ROED)

    # bil 0 har tomt foran sig -> OK
    c0 = x0 + 0.5 * felt
    ax.add_patch(FancyArrowPatch((c0, 35), (c0 + felt, 35), arrowstyle="-|>",
                                 color=GROEN, lw=2.4, mutation_scale=14))
    ax.text(c0 + felt / 2, 38, "OK", ha="center", fontsize=10, color=GROEN,
            weight="bold")
    # bil 2 har en bil foran sig -> blokeret
    c2 = x0 + 2.5 * felt
    ax.add_patch(FancyArrowPatch((c2, 35), (c2 + felt, 35), arrowstyle="-|>",
                                 color=ROED, lw=2.4, mutation_scale=14, alpha=0.35))
    ax.text(c2 + felt / 2, 34.5, "✗", ha="center", va="center", fontsize=17,
            color=ROED, weight="bold")
    ax.text(c2 + felt / 2, 38.5, "BLOKERET", ha="center", fontsize=10, color=ROED,
            weight="bold")
    _note(ax, 50, 12, "Ingen kan overhale. Ingen kan køre ind i hinanden.", fs=11)
    _note(ax, 50, 5, "Ud af den ene regel opstår trafikpropper — helt af sig selv.",
          fs=10.5, farve=BLAA)
    return fig


def tasep_faser():
    """De tre trafikfaser."""
    fig, ax = _laerred()
    _titel(ax, "Tre faser, alt efter $\\alpha$ og $\\beta$")
    rng = np.random.default_rng(2)
    for i, (navn, taet, farve) in enumerate([
            ("Lav tæthed\n$\\alpha$ lille", 0.22, GROEN),
            ("Høj tæthed\n$\\beta$ lille", 0.78, ROED),
            ("Maksimal strøm\nbegge store", 0.5, BLAA)]):
        x0 = 6 + i * 32
        for r in range(9):
            o = (rng.random(11) < taet).astype(int)
            for c in range(11):
                ax.add_patch(Rectangle((x0 + c * 2.3, 36 - r * 2.6), 2.3, 2.6,
                                       facecolor=(BLAEK if o[c] else "white"),
                                       edgecolor=GRAA, lw=0.4))
        ax.text(x0 + 12.6, 42, navn, ha="center", fontsize=10, color=farve,
                weight="bold")
        ax.text(x0 + 12.6, 8, ["fri trafik\n(motorvej søndag)",
                               "prop ved udgangen",
                               "flest biler pr. tid"][i],
                ha="center", fontsize=9, color=BLAEK)
    _note(ax, 50, 2, "tiden løber nedad  ·  sort = en bil", fs=9, farve=GRAA)
    return fig


def hastighedsmodel():
    """Din egen regel: fart ud fra afstand."""
    fig, ax = _laerred()
    _titel(ax, "Skriv din egen hastighedsmodel")
    o = [1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0]
    _vejgitter(ax, 28, o)
    a, b = 10 + 0 * 5.4 + 5.4, 10 + 4 * 5.4
    ax.add_patch(FancyArrowPatch((a, 24), (b, 24), arrowstyle="<->", color=BLAA,
                                 lw=1.8, mutation_scale=11))
    ax.text((a + b) / 2, 19, "afstand = 3", ha="center", fontsize=9.5, color=BLAA)
    ax.text(12.7, 40, "fart", ha="center", fontsize=9.5, color=GROEN)
    ax.add_patch(FancyArrowPatch((12.7, 38), (22, 38), arrowstyle="-|>", color=GROEN,
                                 lw=2.2, mutation_scale=13))
    _note(ax, 50, 12, "hastighedsmodel(fart, afstand)   →   ny fart", fs=12,
          family="monospace")
    _note(ax, 50, 5, "Fartgrænse + en lille tilfældig bremsning  →  "
                     "trafikbølger opstår af sig selv.", fs=10, farve=ROED)
    return fig


def fundamentalt_diagram():
    """Strøm mod tæthed: der findes en ideel tæthed."""
    fig, ax = _laerred()
    _titel(ax, "Det fundamentale diagram")
    d = np.linspace(0, 1, 200)
    s = 4 * d * (1 - d)
    ax.plot(14 + d * 72, 12 + s * 30, color=BLAA, lw=2.6)
    ax.plot([14, 86], [12, 12], color=BLAEK, lw=1.4)
    ax.plot([14, 14], [12, 45], color=BLAEK, lw=1.4)
    ax.text(50, 6, "tæthed (biler pr. felt)  →", ha="center", fontsize=10)
    ax.text(9, 28, "strøm  →", rotation=90, va="center", fontsize=10)
    ax.plot(50, 42, "o", color=ROED, ms=10, zorder=5)
    ax.text(50, 47, "den ideelle tæthed", ha="center", fontsize=10, color=ROED,
            weight="bold")
    ax.text(20, 22, "for få biler\n— tom vej", fontsize=9, color=BLAEK)
    ax.text(70, 22, "for mange biler\n— myldretid", fontsize=9, color=BLAEK)
    return fig


def ising_flip():
    """Spins og naboer; lav T ensretter, høj T roder."""
    fig, ax = _laerred()
    _titel(ax, "Ising: hver magnet vil pege som sine naboer")
    rng = np.random.default_rng(13)
    for i, (navn, T, farve) in enumerate([("lav temperatur\n→ magnetisk", 0.06, BLAA),
                                          ("høj temperatur\n→ rod", 0.5, ROED)]):
        x0 = 12 + i * 48
        s = np.where(rng.random((6, 6)) < T, -1, 1)
        for r in range(6):
            for c in range(6):
                px, py = x0 + c * 5.2, 40 - r * 5.2
                ax.add_patch(FancyArrowPatch((px, py - 1.7), (px, py + 1.7),
                                             arrowstyle="-|>",
                                             color=(BLAA if s[r, c] > 0 else ROED),
                                             lw=1.6, mutation_scale=9))
        ax.text(x0 + 13, 47, navn, ha="center", fontsize=10.5, color=farve,
                weight="bold")
    _note(ax, 50, 8, "Ved en bestemt temperatur $T_c$ forsvinder magnetismen BRAT.",
          fs=11)
    _note(ax, 50, 2.5, "Det er en faseovergang — som is, der smelter.", fs=10,
          farve=GRAA)
    return fig


def skovbrand_regel():
    """Træ vokser, lyn slår ned, ild spreder sig til naboer."""
    fig, ax = _laerred()
    _titel(ax, "Skovbrand: tre simple regler")
    _kasse(ax, 8, 32, 22, 14, "tom", "#5b3a1a", fs=12)
    _kasse(ax, 39, 32, 22, 14, "træ", "#2e8b2e", fs=12)
    _kasse(ax, 70, 32, 22, 14, "ild", "#e23b1e", fs=12)
    _pil(ax, (31, 39), (38, 39), "$p_{vækst}$", BLAEK, fs=9.5, dy=2)
    _pil(ax, (62, 39), (69, 39), "$p_{lyn}$", BLAEK, fs=9.5, dy=2)
    _note(ax, 65.5, 29, "…eller: en nabo brænder", fs=9, farve=ROED)
    ax.add_patch(FancyArrowPatch((81, 31), (19, 31), arrowstyle="-|>", color=BLAEK,
                                 lw=1.8, mutation_scale=14,
                                 connectionstyle="arc3,rad=-0.34"))
    _note(ax, 50, 17, "brænder ned", fs=9.5)
    _note(ax, 50, 8, "Ilden kan kun springe til en NABO — derfor breder den sig "
                     "som en bølge.", fs=10.5, farve=ROED)
    _note(ax, 50, 2.5, "Præcis den samme model som en epidemi.", fs=10, farve=BLAA)
    return fig


def ribosom_paa_mrna():
    """TASEP igen — men nu er bilerne ribosomer. SAMME billede."""
    fig, ax = _laerred()
    _titel(ax, "Ribosomer på et mRNA — det ER TASEP")
    ax.add_patch(Rectangle((10, 26), 76, 8, facecolor=LYS, edgecolor=BLAEK, lw=1.4))
    for i in range(14):
        ax.plot([10 + i * 5.43] * 2, [26, 34], color=GRAA, lw=0.8)
    for i in [0, 2, 3, 6, 8, 9, 10, 13]:
        ax.add_patch(Ellipse((12.7 + i * 5.43, 30), 4.6, 6.6, facecolor=ORANGE,
                             edgecolor=BLAEK, lw=0.8, zorder=3))
    ax.text(48, 22, "mRNA-strengen  ·  hvert felt = én kodon", ha="center", fontsize=9)
    _pil(ax, (2, 30), (9, 30), "$\\alpha$", GROEN, fs=12, dy=2)
    _note(ax, 5, 41, "ribosom\nsætter sig", fs=8.5, farve=GROEN)
    _pil(ax, (87, 30), (95, 30), "$\\beta$", ROED, fs=12, dy=2)
    _note(ax, 91, 41, "PROTEIN\nfærdigt!", fs=8.5, farve=ROED)
    _note(ax, 50, 13, "Ribosomer kan ikke overhale hinanden. De kan holde i kø.", fs=10.5)
    _note(ax, 50, 6, "En trafikprop af ribosomer.  Strømmen = cellens proteinproduktion.",
          fs=10.5, farve=BLAA)
    return fig


# ========================================================================
# NOTEBOOK 2 — Rumlige og komplekse systemer
# ========================================================================
def velblandet_vs_gitter():
    """Alle-møder-alle mod kun-naboer. Den vigtigste figur i hele emnet."""
    fig, ax = _laerred()
    _titel(ax, "Den antagelse, der afgør alt")
    rng = np.random.default_rng(1)
    # venstre: velblandet (komplet graf)
    cx = 26
    a = np.linspace(0, 2 * np.pi, 9)[:-1]
    px, py = cx + 14 * np.cos(a), 28 + 14 * np.sin(a)
    for i in range(8):
        for j in range(i + 1, 8):
            ax.plot([px[i], px[j]], [py[i], py[j]], color=GRAA, lw=0.6, zorder=1)
    ax.scatter(px, py, s=110, color=BLAA, edgecolors=BLAEK, zorder=3)
    ax.scatter([px[0]], [py[0]], s=130, color=ROED, edgecolors=BLAEK, zorder=4)
    ax.text(cx, 47, "VELBLANDET", ha="center", fontsize=11, weight="bold", color=BLAA)
    ax.text(cx, 9, "alle kan smitte alle\n(differentialligningen)", ha="center",
            fontsize=9.5)

    # højre: gitter
    cx = 74
    gx, gy = np.meshgrid(np.arange(4), np.arange(4))
    gx = cx - 11 + gx.ravel() * 7.3
    gy = 16 + gy.ravel() * 7.3
    for i in range(16):
        for j in range(16):
            if abs(gx[i] - gx[j]) + abs(gy[i] - gy[j]) == 7.3:
                ax.plot([gx[i], gx[j]], [gy[i], gy[j]], color=GRAA, lw=0.8, zorder=1)
    ax.scatter(gx, gy, s=110, color=BLAA, edgecolors=BLAEK, zorder=3)
    ax.scatter([gx[5]], [gy[5]], s=130, color=ROED, edgecolors=BLAEK, zorder=4)
    ax.text(cx, 47, "RUMLIGT", ha="center", fontsize=11, weight="bold", color=ROED)
    ax.text(cx, 9, "man smitter kun sine naboer\n(gitteret)", ha="center", fontsize=9.5)
    _note(ax, 50, 3, "Samme $R_0$ — men to helt forskellige epidemier.", fs=10.5,
          farve=ROED)
    return fig


def epidemi_agenter():
    """Folk der går rundt; smitteradius; de to knapper."""
    fig, ax = _laerred()
    _titel(ax, "Epidemi blandt folk, der bevæger sig")
    rng = np.random.default_rng(17)
    ax.add_patch(Rectangle((10, 10), 44, 36, facecolor=LYS, edgecolor=BLAEK, lw=1.4))
    p = rng.random((26, 2)) * [40, 32] + [12, 12]
    ax.scatter(p[3:, 0], p[3:, 1], s=42, color=BLAA, edgecolors=BLAEK, linewidths=0.5)
    ax.scatter(p[:3, 0], p[:3, 1], s=52, color=ROED, edgecolors=BLAEK, linewidths=0.5,
               zorder=4)
    ax.add_patch(Circle((p[0, 0], p[0, 1]), 7, facecolor=ROED, alpha=0.14,
                        edgecolor=ROED, ls="--", lw=1.2))
    for i in range(6):
        a = rng.random() * 2 * np.pi
        ax.add_patch(FancyArrowPatch((p[i + 4, 0], p[i + 4, 1]),
                                     (p[i + 4, 0] + 4 * np.cos(a),
                                      p[i + 4, 1] + 4 * np.sin(a)),
                                     arrowstyle="-|>", color=GRAA, lw=1.2,
                                     mutation_scale=8))
    ax.text(32, 5, "smitteradius", ha="center", fontsize=9, color=ROED)
    _kasse(ax, 60, 32, 34, 12, "fart", BLAA, fs=12)
    _note(ax, 77, 27, "= hvor meget folk mødes\n(nedlukning sænker den)", fs=9)
    _kasse(ax, 60, 12, 34, 12, "andel vaccineret", GROEN, fs=11)
    _note(ax, 77, 7, "= hvor mange der slet\nikke kan smittes", fs=9)
    return fig


def turing_aktivator():
    """Aktivator diffunderer langsomt, hæmmer hurtigt -> mønster."""
    fig, ax = _laerred()
    _titel(ax, "Turing: hvordan et mønster laver sig selv")
    x = np.linspace(-1, 1, 300)
    ax.plot(28 + x * 22, 20 + 18 * np.exp(-(x / 0.22) ** 2), color=ROED, lw=2.6)
    ax.plot(28 + x * 22, 20 + 10 * np.exp(-(x / 0.62) ** 2), color=BLAA, lw=2.6)
    ax.text(28, 41.5, "$V$ aktivator — smal, laver mere af sig selv", ha="center",
            fontsize=8.8, color=ROED)
    ax.text(28, 45.5, "$U$ føde — bred, diffunderer HURTIGT", ha="center",
            fontsize=8.8, color=BLAA)
    ax.plot([28, 28], [14, 20], color=GRAA, lw=1)
    _note(ax, 28, 10, "en plet", fs=9.5, farve=ROED)
    _pil(ax, (54, 20), (60, 20), "", BLAEK, lw=2)
    for cx, cy in [(70, 31), (82, 35), (76, 21), (88, 25), (68, 15), (89, 13)]:
        ax.add_patch(Circle((cx, cy), 4.2, facecolor=ROED, edgecolor="none"))
    ax.add_patch(Rectangle((62, 8), 33, 32, facecolor="none", edgecolor=BLAEK, lw=1.2))
    ax.text(78.5, 4, "pletter", ha="center", fontsize=10, color=ROED, weight="bold")
    _note(ax, 28, 4, "Pletten æder føden omkring sig — så der kan\nikke komme "
                     "en plet lige ved siden af.", fs=9.5)
    return fig


def vicsek_regel():
    """Én regel: flyv som dine naboer, plus lidt støj."""
    fig, ax = _laerred()
    _titel(ax, "Fugleflokken: én regel, ingen leder")
    cx, cy = 30, 26
    ax.add_patch(Circle((cx, cy), 16, facecolor=LYS, edgecolor=BLAA, ls="--", lw=1.4))
    ax.text(cx, cy + 19, "det, fuglen kan se", ha="center", fontsize=9, color=BLAA)
    rng = np.random.default_rng(23)
    vinkler = rng.normal(0.5, 0.35, 6)
    for i, a in enumerate(vinkler):
        r, th = 6 + rng.random() * 8, rng.random() * 2 * np.pi
        px, py = cx + r * np.cos(th), cy + r * np.sin(th)
        ax.add_patch(FancyArrowPatch((px, py), (px + 5 * np.cos(a), py + 5 * np.sin(a)),
                                     arrowstyle="-|>", color=GRAA, lw=1.8,
                                     mutation_scale=11))
    ax.add_patch(FancyArrowPatch((cx, cy), (cx + 8 * np.cos(0.5), cy + 8 * np.sin(0.5)),
                                 arrowstyle="-|>", color=ROED, lw=3, mutation_scale=17,
                                 zorder=6))
    ax.plot(cx, cy, "o", color=ROED, ms=9, zorder=7)
    ax.text(cx + 2, cy - 6, "fuglen selv", fontsize=9, color=ROED)
    ax.add_patch(Wedge((cx, cy), 11, np.rad2deg(0.5) - 22, np.rad2deg(0.5) + 22,
                       facecolor=ROED, alpha=0.12))
    ax.text(cx + 15, cy + 9, "+ støj", fontsize=9.5, color=ROED)
    _kasse(ax, 58, 24, 38, 16,
           "Flyv i naboernes\ngennemsnitlige retning\n— men ikke helt præcist.",
           BLAA, fs=10)
    _note(ax, 77, 15, "Det er ALT. Ud af det kommer en flok.", fs=10, farve=BLAA)
    _note(ax, 50, 5, "Meget støj  →  flokken går i opløsning. "
                     "Det er en faseovergang — som Ising.", fs=10)
    return fig


# ========================================================================
# NOTEBOOK 2 — Samme system, flere metoder
# ========================================================================
def fire_motorer():
    """Ét system, fire motorer — hver med sin antagelse."""
    fig, ax = _laerred()
    _titel(ax, "Ét system. Flere motorer. Hver med sin antagelse.")
    _kasse(ax, 36, 22, 28, 12, "SYSTEMET", BLAEK, fs=12)
    ud = [((4, 39), "Differential-\nligning", BLAA, "antager: MANGE enheder", 1),
          ((72, 39), "Gillespie", ROED, "antager: intet — men langsom", 1),
          ((4, 5), "Monte Carlo", GROEN, "antager: du kan gentage forsøget", -1),
          ((72, 5), "Gitter / agenter", ORANGE, "antager: rummet betyder noget", -1)]
    for (x, y), navn, farve, antag, op in ud:
        _kasse(ax, x, y, 24, 11, navn, farve, fs=9.5)
        ax.text(x + 12, y - 3 if op > 0 else y + 14, antag, ha="center",
                fontsize=8.2, color=farve)
        _pil(ax, (x + 12, y if op > 0 else y + 11), (50, 34 if op > 0 else 22),
             "", GRAA, lw=1.6)
    _note(ax, 50, 17.5, "Er de enige?", fs=10, farve=GRAA)
    return fig


def glat_vs_uddoeen():
    """ODE'en når altid K. Virkeligheden kan uddø."""
    fig, ax = _laerred()
    _titel(ax, "Den glatte kurve, der overser en katastrofe")
    t = np.linspace(0, 1, 300)
    K, y0 = 22, 12
    glat = K / (1 + 9 * np.exp(-6 * t))
    rng = np.random.default_rng(31)
    for f in [BLAA, LILLA, ORANGE]:
        s = glat + np.cumsum(rng.normal(0, 0.42, 300))
        ax.plot(12 + t * 76, y0 + np.clip(s, 0, K + 8), color=f, lw=1.1, alpha=0.9)
    ax.plot(12 + t * 76, y0 + glat, color=BLAEK, lw=3, zorder=5)
    ax.text(90, y0 + glat[-1] + 3, "differentialligningen", fontsize=9.5, ha="right",
            color=BLAEK)

    d = glat[:170] + np.cumsum(rng.normal(-0.32, 0.45, 170))
    d = np.maximum(d, 0)
    nul = int(np.argmax(d <= 0)) if (d <= 0).any() else 169
    ax.plot(12 + t[:nul + 1] * 76, y0 + d[:nul + 1], color=ROED, lw=2.2, zorder=6)
    ax.plot(12 + t[nul] * 76, y0, "x", color=ROED, ms=15, mew=3, zorder=7)
    ax.text(12 + t[nul] * 76 + 3, y0 - 4, "UDDØD", fontsize=10.5, color=ROED,
            weight="bold")
    ax.plot([12, 88], [y0 + K] * 2, color=GRAA, ls=":", lw=1.4)
    ax.text(90, y0 + K, "$K$", fontsize=11, va="center")
    _note(ax, 50, 3, "Differentialligningen kan ALDRIG vise uddøen. Den kender ikke "
                     "til hele tal.", fs=10, farve=ROED)
    return fig


def vaelg_din_motor():
    """Beslutningstræ."""
    fig, ax = _laerred()
    _titel(ax, "Hvilken motor skal du vælge?")
    _kasse(ax, 34, 43, 32, 10, "Hvad ved du om systemet?", BLAEK, fs=10)
    valg = [(2, "Få enheder?\n(10 molekyler)", ROED, "Gillespie"),
            (26, "Betyder rummet\nnoget?", ORANGE, "Gitter / agenter"),
            (50, "Mange, og alle\nmøder alle?", BLAA, "Differentialligning"),
            (74, "Skal du bare have\net gennemsnit?", GROEN, "Monte Carlo")]
    for x, sp, farve, svar in valg:
        _pil(ax, (50, 42), (x + 12, 34), "", GRAA, lw=1.4)
        ax.text(x + 12, 29, sp, ha="center", fontsize=8.8, color=BLAEK)
        _kasse(ax, x, 8, 24, 11, svar, farve, fs=9.5)
        _pil(ax, (x + 12, 23), (x + 12, 19.5), "", farve, lw=1.6)
    _note(ax, 50, 3, "Enhver simulering antager noget. Antagelsen er dér, hvor den lyver.",
          fs=10.5, farve=ROED)
    return fig


# ========================================================================
ALLE = {
    # notebook 1 — differentialligninger
    "euler_trappe": euler_trappe, "tre_motorer": tre_motorer,
    "logistisk_kasse": logistisk_kasse, "henfald_kerner": henfald_kerner,
    "sir_kasser": sir_kasser, "lotka_ring": lotka_ring,
    "planet_spiral": planet_spiral, "kanonkugle": kanonkugle,
    "enzym_maetning": enzym_maetning, "centrale_dogme": centrale_dogme,
    "repressilator_ring": repressilator_ring, "alt_eller_intet": alt_eller_intet,
    # notebook 1 — monte carlo / tilfældig gang
    "mc_pi": mc_pi, "gang_1d": gang_1d, "gang_2d3d": gang_2d3d,
    "ruin_stige": ruin_stige, "polymer_gang": polymer_gang, "drift_urne": drift_urne,
    # notebook 1 — brownske
    "brownsk_spark": brownsk_spark, "sqrt_dt": sqrt_dt,
    "diffusion_sky": diffusion_sky, "aktie_drift_stoej": aktie_drift_stoej,
    "ou_fjeder": ou_fjeder, "celler_smaa": celler_smaa, "neuron_stoej": neuron_stoej,
    # notebook 2 — poisson / gillespie
    "poisson_tidslinje": poisson_tidslinje, "tids_vs_haendelse": tids_vs_haendelse,
    "gillespie_flow": gillespie_flow, "faa_vs_mange": faa_vs_mange,
    "butikskoe": butikskoe, "stoej_i_gener": stoej_i_gener,
    # notebook 2 — gitre og trafik
    "tasep_regel": tasep_regel, "tasep_faser": tasep_faser,
    "hastighedsmodel": hastighedsmodel, "fundamentalt_diagram": fundamentalt_diagram,
    "ising_flip": ising_flip, "skovbrand_regel": skovbrand_regel,
    "ribosom_paa_mrna": ribosom_paa_mrna,
    # notebook 2 — rumlige / komplekse
    "velblandet_vs_gitter": velblandet_vs_gitter, "epidemi_agenter": epidemi_agenter,
    "turing_aktivator": turing_aktivator, "vicsek_regel": vicsek_regel,
    # notebook 2 — samme system, flere metoder
    "fire_motorer": fire_motorer, "glat_vs_uddoeen": glat_vs_uddoeen,
    "vaelg_din_motor": vaelg_din_motor,
}


def som_base64(navn, dpi=150, farver=64):
    """Tegn diagrammet og returnér det som en base64-PNG (til indlejring i markdown)."""
    import io
    import base64
    from PIL import Image
    fig = ALLE[navn]()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB").convert("P", palette=Image.ADAPTIVE,
                                                colors=farver)
    ud = io.BytesIO()
    im.save(ud, format="PNG", optimize=True)
    return base64.b64encode(ud.getvalue()).decode("ascii")


if __name__ == "__main__":
    import os
    mappe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "billeder")
    os.makedirs(mappe, exist_ok=True)
    i_alt = 0
    for navn, funk in ALLE.items():
        fig = funk()
        sti = os.path.join(mappe, navn + ".png")
        fig.savefig(sti, dpi=150, facecolor="white")
        plt.close(fig)
        b = len(som_base64(navn))
        i_alt += b
        print("  %-24s %6.1f KB base64" % (navn, b / 1024))
    print("\n%d diagrammer, %.0f KB base64 i alt" % (len(ALLE), i_alt / 1024))
    print("PNG gemt i %s" % os.path.normpath(mappe))
