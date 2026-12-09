"""Chapter 7 animations and deck stills, authored ONCE here (same pipeline as chapters 2 to 6).

Each registered function builds one figure (and, for animations, a FuncAnimation) and is
self-contained: it uses only numpy, matplotlib.pyplot, FuncAnimation and the colour
constants below (plus local matplotlib / scipy imports). Running this script bakes the GIFs /
PNG stills for the slide decks into ch07/images/. `scripts/sync_ch07_cells.py` copies the SAME
function bodies into the `{code-cell}` blocks of the lecture pages (marker line
`# synced: <name>`), where animations play in the matplotlib JS player.

Run from the repo root:
    .venv/bin/python scripts/make_ch07_animations.py                 # bake everything
    .venv/bin/python scripts/make_ch07_animations.py exchange_maps   # a subset
    .venv/bin/python scripts/sync_ch07_cells.py                      # refresh page cells

Page weight: the JS player embeds every frame as a PNG, so keep animations to 24-48 frames.
Sync strips every line starting with `return`, so inner helpers must not use it (write a
lambda, or fill an array in place) and `update` must not return artists (use blit=False).

Lecture 7.1 (page ch07/01, deck slides/ch07/01) uses the figures in the "lecture 7.1" section; Lecture 7.2
(page ch07/02, deck slides/ch07/02) those in "lecture 7.2"; Lecture 7.3 (page ch07/03-chemical-bond, deck 03)
those in "lecture 7.3", "lecture 7.4" (the two lectures were merged into 7.3 on 2026-12-09) and the last section.
Colours, kept the same in every figure of the chapter: a plain product (not symmetrized) GRAY; a space part that is
symmetric under exchange, and the singlet that goes with it, PURPLE; a space part that is antisymmetric, and the
triplet, ORANGE. Orbitals by angular momentum as in chapter 5: s TEAL, p PURPLE, d ORANGE; a closed inner shell GRAY.
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

OUT = "ch07/images"
GIF_DPI = 200    # 2x: an 8 in figure bakes 1600 px wide, crisp full screen
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"

REGISTRY = {}


def register(fn):
    REGISTRY[fn.__name__] = fn
    return fn


# ============================================================ lecture 7.1: many-electron atoms

# ------------------------------------------------------------ the plan of the chapter: one electron, many electrons, three ideas, atoms, molecules (still)
@register
def many_electron_roadmap():
    from matplotlib.patches import FancyBboxPatch
    W, Ht = 11.0, 4.1
    fig = plt.figure(figsize=(W, Ht))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, Ht); ax.axis("off")
    tint = {GRAY: "#f1f3f5", PURPLE: "#f1ecf7", TEAL: "#e3f1f5", ORANGE: "#fdf0e0", "k": "#f8f9fa"}

    def box(x, y, w, h, lines, col, sizes=(13, 11.5)):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=tint[col], ec=col, lw=1.6, zorder=2))
        n = len(lines)
        for k, line in enumerate(lines):
            dy = (n - 1) / 2 - k
            ax.text(x, y + 0.31 * dy, line, ha="center", va="center", fontsize=sizes[0] if k == 0 else sizes[1],
                    color=col if k == 0 else "k", weight="bold" if k == 0 else None, zorder=3)

    arrow = lambda p, q, col=GRAY: ax.annotate("", xy=q, xytext=p, zorder=1, arrowprops=dict(
        arrowstyle="-|>", color=col, lw=1.5, mutation_scale=15, shrinkA=2, shrinkB=2))
    x1, x2, x3, x4 = 1.05, 3.2, 6.0, 9.4
    ym = 2.05
    box(x1, ym, 1.7, 1.3, ["one electron", "hydrogen atom", "solved: Chapter 5"], GRAY)
    box(x2, ym, 1.9, 1.3, ["many electrons", r"repulsion $1/r_{12}$", "no exact solution"], "k")
    ys = (3.35, 2.05, 0.75)
    box(x3, ys[0], 2.9, 1.0, ["orbitals", "one function for each electron"], TEAL)
    box(x3, ys[1], 2.9, 1.0, ["Pauli principle", "antisymmetric: two per orbital"], PURPLE)
    box(x3, ys[2], 2.9, 1.0, ["average field", "each electron sees a cloud"], ORANGE)
    box(x4, 3.0, 2.5, 1.15, ["atoms", "shells, the periodic table", "Lectures 7.1 and 7.2"], "k")
    box(x4, 1.1, 2.5, 1.15, ["molecules", "bonds, molecular orbitals", "Lecture 7.3"], "k")
    arrow((x1 + 0.85, ym), (x2 - 0.95, ym))
    for y, col in zip(ys, (TEAL, PURPLE, ORANGE)):
        arrow((x2 + 0.95, ym + 0.3 * np.sign(y - ym)), (x3 - 1.45, y), col)
    xj = x3 + 1.45 + 0.42                                           # the three ideas feed both boxes on the right
    for y, col in zip(ys, (TEAL, PURPLE, ORANGE)):
        ax.plot([x3 + 1.45, xj], [y, y], color=col, lw=1.5, zorder=1)
    ax.plot([xj, xj], [ys[2], ys[0]], color=GRAY, lw=1.5, zorder=0)
    arrow((xj, 3.0), (x4 - 1.25, 3.0)); arrow((xj, 1.1), (x4 - 1.25, 1.1))
    fig.savefig(f"{OUT}/many_electron_roadmap.png", dpi=200)
    print("wrote", f"{OUT}/many_electron_roadmap.png")
    return fig, None


# ------------------------------------------------------------ helium twice: two point electrons tied together by r12, and electron 1 in the round cloud of electron 2 (schematic still)
@register
def orbital_picture():
    from matplotlib.colors import LinearSegmentedColormap
    W, Ht, s = 7.0, 3.4, 3.2                                                      # figure and the side of each square panel, inches
    fig = plt.figure(figsize=(W, Ht))
    e1, e2 = np.array([1.05, 0.8]), np.array([0.55, -1.1])                        # where the two electrons are at one instant
    g = np.linspace(-1.7, 1.7, 301)
    X, Y = np.meshgrid(g, g, indexing="ij")
    for j in range(2):
        ax = fig.add_axes([(0.02 + j * (s + 0.56)) / W, 0.1 / Ht, s / W, s / Ht])
        if j == 1:                                                                # electron 2 smeared out over its orbital
            ax.contourf(g, g, np.exp(-2.1 * np.sqrt(X**2 + Y**2)).T, levels=np.linspace(0.065, 1, 14),
                        cmap=LinearSegmentedColormap.from_list("w", ["#ffffff", ORANGE]), extend="max")
            ax.text(0, -1.45, r"cloud of electron 2", ha="center", va="center", fontsize=18, color=ORANGE)
        else:
            ax.plot([0, e2[0]], [0, e2[1]], color=GRAY, lw=1.8, zorder=2)
            ax.plot([e1[0], e2[0]], [e1[1], e2[1]], color=CARDINAL, lw=2.2, ls=(0, (5, 2.5)), zorder=2)
            ax.plot(*e2, "o", color=TEAL, ms=15, zorder=4)
            ax.text(e2[0] + 0.2, e2[1] - 0.05, "2", ha="left", va="center", fontsize=20, color=TEAL)
            ax.text(0.02, -0.66, "$r_2$", ha="center", va="center", fontsize=21, color=GRAY)
            ax.text(1.14, -0.2, "$r_{12}$", ha="center", va="center", fontsize=21, color=CARDINAL)
        ax.plot([0, e1[0]], [0, e1[1]], color=GRAY, lw=1.8, zorder=2)
        ax.plot(*e1, "o", color=TEAL, ms=15, zorder=4)
        ax.text(e1[0] + 0.22, e1[1] + 0.1, "1", ha="left", va="center", fontsize=20, color=TEAL)
        ax.text(0.38, 0.62, "$r_1$", ha="center", va="center", fontsize=21, color=GRAY)
        ax.plot(0, 0, "o", color="k", ms=10, zorder=5)
        ax.text(-0.16, 0.24, "$+2$", ha="right", va="center", fontsize=18)
        ax.set_xlim(-1.55 + 0.45 * (1 - j), 1.55 + 0.45 * (1 - j)); ax.set_ylim(-1.6, 1.5); ax.set_aspect("equal"); ax.axis("off")
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, Ht); ax.axis("off"); ax.patch.set_alpha(0)
    ax.annotate("", xy=(0.02 + s + 0.5, Ht / 2), xytext=(0.02 + s - 0.1, Ht / 2),
                arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=2, mutation_scale=22))
    fig.savefig(f"{OUT}/orbital_picture.png", dpi=200)
    print("wrote", f"{OUT}/orbital_picture.png")
    return fig, None


# ------------------------------------------------------------ what a product of two orbitals says: one curve for each particle, and the map of both positions is their product (still)
@register
def orbital_product():
    from matplotlib.colors import LinearSegmentedColormap
    x = np.linspace(0, 1, 241)
    a, b = np.sqrt(2) * np.sin(np.pi * x), np.sqrt(2) * np.sin(2 * np.pi * x)     # box states n = 1 and n = 2
    W, Ht, s = 5.85, 6.15, 3.85                                                   # figure and the side of the square map, inches
    L0, B0 = 1.8, 1.72                                                            # lower left corner of the map
    fig = plt.figure(figsize=(W, Ht))
    ax = fig.add_axes([L0 / W, B0 / Ht, s / W, s / Ht])
    ax.contourf(x, x, np.outer(a**2, b**2).T, levels=np.linspace(0, 4.2, 15),
                cmap=LinearSegmentedColormap.from_list("w", ["#ffffff", GRAY]))
    p1, p2 = 0.36, 0.75                                                           # one point of the map: particle 1 at p1, particle 2 at p2
    ax.plot([p1, p1], [0, p2], color=CARDINAL, lw=1.3, ls=":"); ax.plot([0, p1], [p2, p2], color=CARDINAL, lw=1.3, ls=":")
    ax.plot(p1, p2, "o", color=CARDINAL, ms=8, zorder=5)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])
    fig.text((L0 + s / 2) / W, (B0 + s + 0.1) / Ht, r"$|a(x_1)|^2\,|b(x_2)|^2$", ha="center", va="bottom", fontsize=17, color=GRAY)
    axb = fig.add_axes([L0 / W, 0.62 / Ht, s / W, 0.95 / Ht])                     # particle 1, below the map
    axb.fill_between(x, 0, a**2, color=TEAL, alpha=0.16, lw=0); axb.plot(x, a**2, color=TEAL, lw=2.5)
    axb.plot([p1, p1], [0, 2.3], color=CARDINAL, lw=1.3, ls=":")
    axb.plot(p1, 2 * np.sin(np.pi * p1) ** 2, "o", color=CARDINAL, ms=6.5, zorder=5)
    axb.set_xlim(0, 1); axb.set_ylim(0, 2.3); axb.set_yticks([]); axb.set_xticks([0, 1]); axb.set_xticklabels(["0", "$L$"])
    axb.set_xlabel("$x_1$", fontsize=17, labelpad=-8); axb.tick_params(labelsize=14.5, length=3)
    axl = fig.add_axes([0.7 / W, B0 / Ht, 0.95 / W, s / Ht])                      # particle 2, left of the map, turned on its side
    axl.fill_betweenx(x, 0, b**2, color=TEAL, alpha=0.16, lw=0); axl.plot(b**2, x, color=TEAL, lw=2.5)
    axl.plot([0, 2.3], [p2, p2], color=CARDINAL, lw=1.3, ls=":")
    axl.plot(2 * np.sin(2 * np.pi * p2) ** 2, p2, "o", color=CARDINAL, ms=6.5, zorder=5)
    axl.set_xlim(2.3, 0); axl.set_ylim(0, 1); axl.set_xticks([]); axl.set_yticks([0, 1]); axl.set_yticklabels(["0", "$L$"])
    axl.set_ylabel("$x_2$", fontsize=17, labelpad=0, rotation=0, va="center"); axl.tick_params(labelsize=14.5, length=3)
    for axis in (axb, axl):
        for side in ("top", "right", "left", "bottom"):
            axis.spines[side].set_visible(False)
    axb.spines["bottom"].set_visible(True); axl.spines["left"].set_visible(True)
    fig.text((L0 - 0.2) / W, (0.62 + 0.45) / Ht, r"$|a(x_1)|^2$", ha="right", va="center", fontsize=17, color=TEAL)
    fig.text((0.7 + 0.5) / W, (B0 + s + 0.1) / Ht, r"$|b(x_2)|^2$", ha="center", va="bottom", fontsize=17, color=TEAL)
    fig.savefig(f"{OUT}/orbital_product.png", dpi=200)
    print("wrote", f"{OUT}/orbital_product.png")
    return fig, None


# ------------------------------------------------------------ two particles in a box: the density of a product, of the symmetric and of the antisymmetric combination on the (x1, x2) plane (still)
@register
def exchange_maps():
    from matplotlib.colors import LinearSegmentedColormap
    x = np.linspace(0, 1, 241)
    a, b = np.sqrt(2) * np.sin(np.pi * x), np.sqrt(2) * np.sin(2 * np.pi * x)     # box states n = 1 and n = 2
    ab, ba = np.outer(a, b), np.outer(b, a)                                       # a(x1) b(x2) and b(x1) a(x2)
    panels = [(ab**2, GRAY, r"$a(1)\,b(2)$"),
              ((ab + ba) ** 2 / 2, PURPLE, r"$a(1)\,b(2) + b(1)\,a(2)$"),
              ((ab - ba) ** 2 / 2, ORANGE, r"$a(1)\,b(2) - b(1)\,a(2)$")]
    fig = plt.figure(figsize=(9.8, 3.75))
    for j, (rho, col, lab) in enumerate(panels):
        ax = fig.add_axes([0.07 + 0.32 * j, 0.25, 0.25, 0.25 * 9.8 / 3.75])
        cmap = LinearSegmentedColormap.from_list("w", ["#ffffff", col])
        ax.contourf(x, x, rho.T, levels=np.linspace(0, 8.4, 15), cmap=cmap, extend="max")
        ax.plot([0, 1], [0, 1], color="k", lw=1.1, ls=(0, (4, 3)))
        ax.set_xticks([0, 1]); ax.set_xticklabels(["0", "$L$"]); ax.set_yticks([0, 1]); ax.set_yticklabels(["0", "$L$"])
        ax.tick_params(labelsize=12, length=3)
        ax.set_xlabel("$x_1$", fontsize=14, labelpad=-6); ax.set_ylabel("$x_2$", fontsize=14, labelpad=2, rotation=0, va="center")
        fig.text(0.07 + 0.32 * j + 0.125, 0.035, lab, ha="center", va="bottom", fontsize=14.5, color=col)
        if j == 0:
            ax.text(0.8, 0.86, "$x_1 = x_2$", fontsize=12, ha="center", va="center", rotation=45,
                    bbox=dict(fc="white", ec="none", pad=1.5, alpha=0.85))
    fig.savefig(f"{OUT}/exchange_maps.png", dpi=200)
    print("wrote", f"{OUT}/exchange_maps.png")
    return fig, None


# ------------------------------------------------------------ how far apart the two particles are: the distribution of x1 - x2 for the three wavefunctions (still)
@register
def fermi_hole():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    N = 400
    x = (np.arange(N) + 0.5) / N
    a, b = np.sqrt(2) * np.sin(np.pi * x), np.sqrt(2) * np.sin(2 * np.pi * x)
    ab, ba = np.outer(a, b), np.outer(b, a)
    s = np.arange(-(N - 1), N) / N                                                # the separation x1 - x2
    fig, ax = plt.subplots(figsize=(8.0, 4.3))
    for rho, col, ls, lab in ((ab**2, GRAY, (0, (5, 3)), "product"), ((ab + ba) ** 2 / 2, PURPLE, "-", "symmetric"),
                              ((ab - ba) ** 2 / 2, ORANGE, "-", "antisymmetric")):
        P = np.array([np.trace(rho, offset=-k) for k in range(-(N - 1), N)]) / N  # sum over all pairs with x1 - x2 = s
        if ls == "-":
            ax.fill_between(s, 0, P, color=col, alpha=0.16, lw=0)
        ax.plot(s, P, color=col, lw=2.6 if ls == "-" else 1.8, ls=ls, label=lab)
    ax.annotate("Fermi hole", xy=(0, 0.02), xytext=(0, 0.55), ha="center", fontsize=13, color=ORANGE,
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.4))
    ax.set_xlim(-1, 1); ax.set_ylim(0, 3.3)
    ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(["$-L$", "$-L/2$", "0", "$L/2$", "$L$"]); ax.set_yticks([])
    ax.tick_params(labelsize=12.5); ax.spines["left"].set_visible(False)
    ax.set_xlabel("separation $x_1 - x_2$", fontsize=13)
    ax.legend(loc="upper right", frameon=False, fontsize=12.5, handlelength=2.4)
    fig.subplots_adjust(left=0.04, right=0.97, top=0.97, bottom=0.15)
    fig.savefig(f"{OUT}/fermi_hole.png", dpi=200)
    print("wrote", f"{OUT}/fermi_hole.png")
    return fig, None


# ------------------------------------------------------------ helium 1s2s: four ways to place two spins; the outer two are triplet states, the middle two combine into one triplet and one singlet state (schematic still)
@register
def spin_arrangements():
    from matplotlib.patches import FancyBboxPatch
    W, Ht = 9.0, 3.5
    fig = plt.figure(figsize=(W, Ht))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, Ht); ax.axis("off")
    xs = (1.75, 3.85, 5.45, 7.55)                                   # centers of the four pictures
    spins = ((1, 1), (1, -1), (-1, 1), (-1, -1))                    # spin of the 1s and of the 2s electron
    y1s, y2s, DARK = 1.75, 2.75, "#343a40"
    for x0, x1, col in ((0.95, 2.55, "#fdf0e0"), (3.05, 6.25, "#f1f3f5"), (6.75, 8.35, "#fdf0e0")):
        ax.add_patch(FancyBboxPatch((x0, 1.25), x1 - x0, 2.05, boxstyle="round,pad=0,rounding_size=0.12", fc=col, ec="none"))
    for x, (sa, sb) in zip(xs, spins):
        for y, sg in ((y1s, sa), (y2s, sb)):
            ax.plot([x - 0.42, x + 0.42], [y, y], color=DARK, lw=2.2)
            ax.annotate("", xy=(x, y + 0.36 * sg), xytext=(x, y - 0.36 * sg),
                        arrowprops=dict(arrowstyle="-|>", color=DARK, lw=2.4, mutation_scale=17, shrinkA=0, shrinkB=0))
    ax.text(0.72, y1s, "1s", ha="right", va="center", fontsize=15); ax.text(0.72, y2s, "2s", ha="right", va="center", fontsize=15)
    ax.text(xs[0], 0.92, r"$M_S = +1$", ha="center", va="center", fontsize=14.5)
    ax.text(4.65, 0.92, r"$M_S = 0$, twice", ha="center", va="center", fontsize=14.5)
    ax.text(xs[3], 0.92, r"$M_S = -1$", ha="center", va="center", fontsize=14.5)
    ax.text(xs[0], 0.42, "triplet", ha="center", va="center", fontsize=14.5, color=ORANGE)
    ax.text(xs[3], 0.42, "triplet", ha="center", va="center", fontsize=14.5, color=ORANGE)
    ax.text(4.55, 0.42, "one triplet state", ha="right", va="center", fontsize=14.5, color=ORANGE)
    ax.text(4.75, 0.42, "one singlet state", ha="left", va="center", fontsize=14.5, color=PURPLE)
    ax.text(4.65, 0.42, "+", ha="center", va="center", fontsize=14.5, color=GRAY)
    fig.savefig(f"{OUT}/spin_arrangements.png", dpi=200)
    print("wrote", f"{OUT}/spin_arrangements.png")
    return fig, None


# ------------------------------------------------------------ squaring the two combinations: the direct terms, plus or minus the cross term, give the symmetric and the antisymmetric map (still)
@register
def exchange_terms():
    from matplotlib.colors import LinearSegmentedColormap
    x = np.linspace(0, 1, 241)
    a, b = np.sqrt(2) * np.sin(np.pi * x), np.sqrt(2) * np.sin(2 * np.pi * x)     # box states n = 1 and n = 2
    ab, ba = np.outer(a, b), np.outer(b, a)                                       # a(x1) b(x2) and b(x1) a(x2)
    direct, cross = (ab**2 + ba**2) / 2, ab * ba
    W, Ht, s, B0 = 11.2, 3.2, 2.15, 0.82                                          # figure, side of each map and its bottom edge, inches
    lefts = (0.62, 3.5, 6.38, 8.9)
    panels = [(direct, GRAY, "direct terms"), (cross, "k", "cross term"),
              (direct + cross, PURPLE, r"$+$ : symmetric"), (direct - cross, ORANGE, r"$-$ : antisymmetric")]
    fig = plt.figure(figsize=(W, Ht))
    for j, (rho, col, lab) in enumerate(panels):
        ax = fig.add_axes([lefts[j] / W, B0 / Ht, s / W, s / Ht])
        if j == 1:                                                                # the cross term has a sign: teal positive, red negative
            ax.contourf(x, x, rho.T, levels=np.linspace(-2.4, 2.4, 17), cmap=LinearSegmentedColormap.from_list("d", [CARDINAL, "#ffffff", TEAL]))
            for px, py, sg in ((0.27, 0.27, "+"), (0.73, 0.73, "+"), (0.27, 0.73, "\u2212"), (0.73, 0.27, "\u2212")):
                ax.text(px, py, sg, ha="center", va="center", fontsize=17, color="white", weight="bold")
        else:
            ax.contourf(x, x, rho.T, levels=np.linspace(0, 4.8, 15), cmap=LinearSegmentedColormap.from_list("w", ["#ffffff", col]))
        ax.plot([0, 1], [0, 1], color="k", lw=1.1, ls=(0, (4, 3)))
        ax.set_xticks([]); ax.set_yticks([])
        if j == 0:
            ax.set_xticks([0, 1]); ax.set_yticks([0, 1]); ax.tick_params(labelsize=12, length=3)
            ax.set_xticklabels(["0", "$L$"]); ax.set_yticklabels(["0", "$L$"])
            ax.set_xlabel("$x_1$", fontsize=14, labelpad=-6); ax.set_ylabel("$x_2$", fontsize=14, labelpad=2, rotation=0, va="center")
        fig.text((lefts[j] + s / 2) / W, 0.1 / Ht, lab, ha="center", va="bottom", fontsize=14.5, color=col)
    ymid = (B0 + s / 2) / Ht
    fig.text((lefts[0] + s + lefts[1]) / 2 / W, ymid, r"$\pm$", ha="center", va="center", fontsize=32)
    fig.text((lefts[1] + s + lefts[2]) / 2 / W, ymid, "=", ha="center", va="center", fontsize=32)
    fig.savefig(f"{OUT}/exchange_terms.png", dpi=200)
    print("wrote", f"{OUT}/exchange_terms.png")
    return fig, None


# ------------------------------------------------------------ helium 1s2s: the Coulomb integral raises the configuration, the exchange integral splits it into singlet and triplet (still)
@register
def helium_levels():
    E_S, E_T = 20.616, 19.820                                       # 1s2s singlet and triplet above the ground state, eV (NIST)
    mid, K = 0.5 * (E_S + E_T), 0.5 * (E_S - E_T)
    fig, ax = plt.subplots(figsize=(6.9, 3.6))
    ax.hlines(mid, 0.3, 1.9, color=GRAY, lw=3)
    ax.text(1.1, mid + 0.07, r"$E_{1s} + E_{2s} + J$", ha="center", va="bottom", fontsize=14, color=GRAY)
    ax.hlines(E_S, 3.1, 4.7, color=PURPLE, lw=3.4)
    for dy in (-0.035, 0, 0.035):                                   # the triplet is three states of one energy
        ax.hlines(E_T + dy, 3.1, 4.7, color=ORANGE, lw=2.2)
    ax.plot([1.9, 3.1], [mid, E_S], color=GRAY, lw=1, ls=":"); ax.plot([1.9, 3.1], [mid, E_T], color=GRAY, lw=1, ls=":")
    ax.annotate("", xy=(2.5, E_S - 0.11), xytext=(2.5, mid + 0.02), arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=1.6, mutation_scale=14))
    ax.annotate("", xy=(2.5, E_T + 0.11), xytext=(2.5, mid - 0.02), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6, mutation_scale=14))
    ax.text(2.4, mid + 0.17, "$+K$", ha="right", va="center", fontsize=14, color=PURPLE)
    ax.text(2.4, mid - 0.17, "$-K$", ha="right", va="center", fontsize=14, color=ORANGE)
    ax.text(4.85, E_S, r"singlet, $S = 0$", ha="left", va="center", fontsize=13.5, color=PURPLE)
    ax.text(4.85, E_T, r"triplet, $S = 1$", ha="left", va="center", fontsize=13.5, color=ORANGE)
    ax.text(6.75, E_S, f"{E_S:.2f} eV", ha="left", va="center", fontsize=13.5)
    ax.text(6.75, E_T, f"{E_T:.2f} eV", ha="left", va="center", fontsize=13.5)
    ax.text(3.9, E_S + 0.08, "space symmetric", ha="center", va="bottom", fontsize=12.5, color=PURPLE)
    ax.text(3.9, E_T - 0.1, "space antisymmetric", ha="center", va="top", fontsize=12.5, color=ORANGE)
    ax.set_xlim(0, 8.3); ax.set_ylim(19.45, 21.0); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/helium_levels.png", dpi=200)
    print("wrote", f"{OUT}/helium_levels.png")
    return fig, None


# ------------------------------------------------------------ excited helium: every configuration 1s nl as a singlet and a triplet side by side, with the gap between them (still; NIST energies)
@register
def helium_grotrian():
    # (configuration, column, singlet, triplet): energies in eV above the ground state 1s^2 (NIST)
    levels = [("1s2s", 0, 20.6158, 19.8196), ("1s3s", 0, 22.9203, 22.7185), ("1s2p", 1, 21.2180, 20.9641),
              ("1s3p", 1, 23.0870, 23.0071), ("1s3d", 2, 23.0741, 23.0736)]
    fig, ax = plt.subplots(figsize=(7.4, 4.7))
    xc = (1.5, 4.3, 7.1)
    for conf, c, ES, ET in levels:
        x = xc[c]
        ax.hlines(ES, x - 0.62, x - 0.06, color=PURPLE, lw=3.4); ax.hlines(ET, x + 0.06, x + 0.62, color=ORANGE, lw=3.4)
        ax.text(x, ES + 0.1, conf, ha="center", va="bottom", fontsize=13.5, color=GRAY)
        gap = ES - ET
        ax.text(x, ET - 0.11, f"{gap:.2f} eV" if gap > 0.01 else f"{gap:.4f} eV", ha="center", va="top", fontsize=13)
    for x, L in zip(xc, "SPD"):
        ax.text(x - 0.34, 24.95, rf"$^1{L}$", ha="center", va="bottom", fontsize=15, color=PURPLE)
        ax.text(x + 0.34, 24.95, rf"$^3{L}$", ha="center", va="bottom", fontsize=15, color=ORANGE)
    ax.axhline(24.5874, color=GRAY, lw=1.3, ls=(0, (5, 3)))
    ax.text(8.55, 24.5, r"He$^+$ + e$^-$", ha="right", va="top", fontsize=12.5, color=GRAY)
    ax.set_xlim(0, 8.6); ax.set_ylim(19.3, 25.4); ax.set_xticks([])
    ax.set_yticks([20, 21, 22, 23, 24]); ax.tick_params(labelsize=12.5)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_ylabel("energy above $1s^2$ (eV)", fontsize=13)
    fig.subplots_adjust(left=0.1, right=0.99, top=0.99, bottom=0.03)
    fig.savefig(f"{OUT}/helium_grotrian.png", dpi=200)
    print("wrote", f"{OUT}/helium_grotrian.png")
    return fig, None


# ------------------------------------------------------------ lithium: the 2s and 2p electron in the field of the nucleus and the 1s^2 core; the charge each one feels (still)
@register
def shielding_penetration():
    from scipy.linalg import eigh_tridiagonal
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    zeta = 2.69                                                     # exponent of the 1s orbitals of the core
    dr = 0.01; r = np.arange(1, 4001) * dr
    Zeff = 1 + 2 * np.exp(-2 * zeta * r) * (1 + zeta * r)           # nucleus + 3, minus the core charge inside r
    V = -Zeff / r
    off = -0.5 / dr**2 * np.ones(len(r) - 1)
    u = {}
    for name, l, k in (("2s", 0, 1), ("2p", 1, 0)):                 # the second l = 0 state and the first l = 1 state
        w, vec = eigh_tridiagonal(1 / dr**2 + V + l * (l + 1) / (2 * r**2), off, select="i", select_range=(k, k))
        u[name] = vec[:, 0] ** 2 / dr
    core = 4 * zeta**3 * r**2 * np.exp(-2 * zeta * r)               # radial distribution of one 1s electron
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.8, 4.8), sharex=True, gridspec_kw={"height_ratios": [1.5, 1], "hspace": 0.12})
    ax.fill_between(r, 0, 0.42 * core, color=GRAY, alpha=0.3, lw=0)
    ax.text(0.62, 0.52, r"$1s^2$ core", fontsize=13, color=GRAY, ha="left", va="center")
    for name, col in (("2s", TEAL), ("2p", PURPLE)):
        ax.fill_between(r, 0, u[name], color=col, alpha=0.12, lw=0); ax.plot(r, u[name], color=col, lw=2.6)
    ax.text(5.0, 0.215, "2s", fontsize=14, color=TEAL, ha="left"); ax.text(2.2, 0.24, "2p", fontsize=14, color=PURPLE, ha="right")
    ax.set_ylim(0, 0.62); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_ylabel("$P(r)$", fontsize=13)
    bx.plot(r, Zeff, color="k", lw=2.6)
    for z in (1, 3):
        bx.axhline(z, color=GRAY, lw=1, ls=":")
    bx.set_ylim(0.6, 3.3); bx.set_yticks([1, 2, 3]); bx.set_ylabel(r"$Z_{\mathrm{eff}}(r)$", fontsize=13)
    bx.set_xlim(0, 10); bx.set_xlabel("$r$ ($a_0$)", fontsize=13); bx.tick_params(labelsize=12)
    fig.subplots_adjust(left=0.1, right=0.98, top=0.98, bottom=0.12)
    fig.savefig(f"{OUT}/shielding_penetration.png", dpi=200)
    print("wrote", f"{OUT}/shielding_penetration.png")
    return fig, None


# ------------------------------------------------------------ the charge felt by a 2s and a 2p electron from lithium to neon (still; Clementi and Raimondi 1963)
@register
def zeff_row():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    sym = ["Li", "Be", "B", "C", "N", "O", "F", "Ne"]
    Z = np.arange(3, 11)
    z2s = [1.279, 1.912, 2.576, 3.217, 3.847, 4.492, 5.128, 5.758]  # Clementi and Raimondi, J. Chem. Phys. 38, 2686 (1963)
    z2p = [2.421, 3.136, 3.834, 4.453, 5.100, 5.758]                # boron to neon
    fig, ax = plt.subplots(figsize=(6.9, 4.5))
    ax.plot(Z, Z - 2, color=GRAY, lw=1.6, ls=(0, (5, 3)))
    ax.text(8.9, 7.1, r"$Z - 2$", ha="right", va="bottom", fontsize=14, color=GRAY)
    ax.plot(Z, z2s, "o-", color=TEAL, lw=2.4, ms=8, label="2s"); ax.plot(Z[2:], z2p, "o-", color=PURPLE, lw=2.4, ms=8, label="2p")
    ax.legend(loc="upper left", frameon=False, fontsize=14.5, handlelength=1.6)
    ax.set_xticks(Z); ax.set_xticklabels(sym); ax.set_xlim(2.6, 10.4); ax.set_ylim(0, 8.6)
    ax.set_yticks([0, 2, 4, 6, 8]); ax.tick_params(labelsize=13)
    ax.set_ylabel(r"effective charge $Z_{\mathrm{eff}}$", fontsize=13.5)
    fig.subplots_adjust(left=0.11, right=0.98, top=0.97, bottom=0.09)
    fig.savefig(f"{OUT}/zeff_row.png", dpi=200)
    print("wrote", f"{OUT}/zeff_row.png")
    return fig, None


# ------------------------------------------------------------ hydrogen's shells beside the orbital order of a many-electron atom (schematic still)
@register
def aufbau_split():
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    col = {"s": TEAL, "p": PURPLE, "d": ORANGE}
    shells = {1: 0.4, 2: 2.3, 3: 3.75, 4: 4.75}                     # hydrogen: one energy for each n (schematic heights)
    for n, y in shells.items():
        ax.hlines(y, 0.5, 1.9, color=GRAY, lw=3)
        ax.text(0.38, y, rf"$n = {n}$", ha="right", va="center", fontsize=13.5, color=GRAY)
    order = [("1s", 0.0), ("2s", 1.55), ("2p", 2.15), ("3s", 3.05), ("3p", 3.5), ("4s", 4.05), ("3d", 4.35), ("4p", 4.8)]
    xs = {"s": 3.6, "p": 4.9, "d": 6.2}
    for name, y in order:
        n, l = int(name[0]), name[1]
        ax.hlines(y, xs[l], xs[l] + 0.95, color=col[l], lw=3.4)
        ax.text(xs[l] + 1.02, y, name, ha="left", va="center", fontsize=13.5, color=col[l])
        ax.plot([1.9, xs[l]], [shells[n], y], color=GRAY, lw=0.8, ls=":")
    for l, cap in (("s", 2), ("p", 6), ("d", 10)):
        ax.text(xs[l] + 0.47, -0.62, f"holds {cap}", ha="center", va="center", fontsize=12.5, color=col[l])
    ax.text(1.2, 5.35, "hydrogen", ha="center", va="center", fontsize=13.5, color=GRAY)
    ax.text(5.35, 5.35, "many-electron atom", ha="center", va="center", fontsize=13.5)
    ax.annotate("", xy=(-0.55, 5.0), xytext=(-0.55, 0.2), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.3, mutation_scale=14))
    ax.text(-0.72, 2.6, "energy", ha="right", va="center", rotation=90, fontsize=13)
    ax.set_xlim(-1.1, 7.8); ax.set_ylim(-0.95, 5.65); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/aufbau_split.png", dpi=200)
    print("wrote", f"{OUT}/aufbau_split.png")
    return fig, None


# ------------------------------------------------------------ first ionization energies of the elements H to Kr: the shells made visible (still)
@register
def ionization_energies():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    sym = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr".split()
    IE = [13.598, 24.587, 5.392, 9.323, 8.298, 11.260, 14.534, 13.618, 17.423, 21.565, 5.139, 7.646, 5.986, 8.152,
          10.487, 10.360, 12.968, 15.760, 4.341, 6.113, 6.561, 6.828, 6.746, 6.767, 7.434, 7.902, 7.881, 7.640,
          7.726, 9.394, 5.999, 7.899, 9.789, 9.752, 11.814, 14.000]                 # eV (NIST)
    Z = np.arange(1, 37)
    block = lambda z: "s" if z in (1, 2, 3, 4, 11, 12, 19, 20) else "d" if 21 <= z <= 30 else "p"
    col = {"s": TEAL, "p": PURPLE, "d": ORANGE}
    fig, ax = plt.subplots(figsize=(9.4, 4.3))
    ax.plot(Z, IE, color=GRAY, lw=1.4, zorder=1)
    for z, e in zip(Z, IE):
        ax.plot(z, e, "o", ms=7.5, color=col[block(z)], zorder=2)
    for z in (2, 10, 18, 36, 3, 11, 19, 5, 8):
        up = z in (2, 10, 18, 36)
        ax.text(z, IE[z - 1] + (1.0 if up else -1.2), sym[z - 1], ha="center", va="bottom" if up else "top", fontsize=13)
    for name, c, xx in (("s block", TEAL, 24.0), ("p block", PURPLE, 28.3), ("d block", ORANGE, 32.6)):
        ax.plot(xx, 23.6, "o", ms=7.5, color=c); ax.text(xx + 0.6, 23.6, name, ha="left", va="center", fontsize=12.5, color=c)
    ax.set_xlim(0, 37); ax.set_ylim(0, 27.5)
    ax.set_xticks([1, 5, 10, 15, 20, 25, 30, 35]); ax.set_yticks([0, 5, 10, 15, 20, 25]); ax.tick_params(labelsize=12)
    ax.set_xlabel("atomic number $Z$", fontsize=13); ax.set_ylabel("first ionization energy (eV)", fontsize=13)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.97, bottom=0.14)
    fig.savefig(f"{OUT}/ionization_energies.png", dpi=200)
    print("wrote", f"{OUT}/ionization_energies.png")
    return fig, None


# ------------------------------------------------------------ carbon: the 15 states of 2p^2 split into three terms (still)
@register
def carbon_terms():
    terms = [(r"$^3P$", 0.0, 9, ORANGE), (r"$^1D$", 1.264, 5, PURPLE), (r"$^1S$", 2.684, 1, PURPLE)]   # eV above the ground term (NIST)
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    y0 = 1.25                                                       # where the unsplit configuration is drawn (schematic)
    ax.hlines(y0, 0.3, 1.9, color=GRAY, lw=3)
    ax.text(1.1, y0 + 0.13, r"$1s^2\,2s^2\,2p^2$", ha="center", va="bottom", fontsize=14, color=GRAY)
    ax.text(1.1, y0 - 0.13, "15 states", ha="center", va="top", fontsize=12.5, color=GRAY)
    for lab, E, g, col in terms:
        ax.hlines(E, 3.0, 4.6, color=col, lw=3.4)
        ax.plot([1.9, 3.0], [y0, E], color=GRAY, lw=1, ls=":")
        ax.text(4.75, E, lab, ha="left", va="center", fontsize=15, color=col)
        ax.text(5.5, E, f"{g} state" + ("s" if g > 1 else ""), ha="left", va="center", fontsize=12.5, color=col)
        ax.text(6.9, E, f"{E:.2f} eV", ha="left", va="center", fontsize=13)
    ax.set_xlim(0, 8.2); ax.set_ylim(-0.4, 3.05); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/carbon_terms.png", dpi=200)
    print("wrote", f"{OUT}/carbon_terms.png")
    return fig, None


# ============================================================ lecture 7.2: the Hartree-Fock method
# Helium on the radial grid of Lecture 5.1 (dr = 0.01 bohr, atomic units). u(r) = r R(r), P = u^2. The cloud of one
# 1s electron repels the other with J(r) = (charge inside r) / r + (potential of the charge outside r), and the
# orbital obeys [-1/2 d^2/dr^2 - 2/r + J(r)] u = eps u. Starting from J = 0 (the hydrogenlike orbital of He+), the
# energy of the product runs -2.7497, -2.8521, -2.8606, -2.8613, ... hartree; the Hartree-Fock limit is -2.8617.
# Colours: the average field and Hartree-Fock ORANGE (as in many_electron_roadmap), an orbital TEAL, exact black.

# ------------------------------------------------------------ helium: one electron in the field of the nucleus and of the other electron's cloud (still)
@register
def mean_field_helium():
    from scipy.linalg import eigh_tridiagonal
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    dr = 0.01; r = np.arange(1, 3001) * dr
    off = -np.ones(len(r) - 1) / (2 * dr**2)
    J = np.zeros_like(r)
    for it in range(14):                                            # the self-consistent loop of the page's cell
        eps, u = eigh_tridiagonal(1 / dr**2 - 2 / r + J, off, select="i", select_range=(0, 0))
        P = u[:, 0] ** 2 / dr
        J = (np.cumsum(P) - P / 2) * dr / r + (np.cumsum((P / r)[::-1])[::-1] - P / r / 2) * dr
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.8, 4.9), sharex=True, gridspec_kw={"height_ratios": [1, 1.5], "hspace": 0.1})
    ax.fill_between(r, 0, P, color=TEAL, alpha=0.22, lw=0); ax.plot(r, P, color=TEAL, lw=2.6)
    ax.text(1.45, 0.52, "cloud of the other electron", fontsize=13, color=TEAL, ha="left", va="center")
    ax.set_ylim(0, 1.05); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_ylabel("$P(r)$", fontsize=13)
    bx.plot(r, -1 / r, color=GRAY, lw=1.8, ls=(0, (1, 2)), label=r"$-1/r$: nucleus fully screened")
    bx.plot(r, -2 / r + J, color=ORANGE, lw=2.8, label=r"$-2/r + J(r)$: nucleus and cloud")
    bx.plot(r, -2 / r, color=GRAY, lw=1.8, ls=(0, (5, 3)), label=r"$-2/r$: bare nucleus")
    bx.legend(loc="lower right", frameon=False, fontsize=12.5, handlelength=2.4)
    bx.set_ylim(-5, 0); bx.set_yticks([-4, -2, 0]); bx.set_ylabel(r"potential energy ($E_h$)", fontsize=12.5)
    bx.set_xlim(0, 5); bx.set_xlabel("$r$ ($a_0$)", fontsize=13); bx.tick_params(labelsize=12)
    fig.subplots_adjust(left=0.11, right=0.98, top=0.98, bottom=0.12)
    fig.savefig(f"{OUT}/mean_field_helium.png", dpi=200)
    print("wrote", f"{OUT}/mean_field_helium.png")
    return fig, None


# ------------------------------------------------------------ the self-consistent field loop as a flow chart (still)
@register
def scf_loop():
    from matplotlib.patches import FancyBboxPatch
    W, Ht = 10.6, 3.3
    fig = plt.figure(figsize=(W, Ht))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, Ht); ax.axis("off")
    tint = {GRAY: "#f1f3f5", TEAL: "#e3f1f5", ORANGE: "#fdf0e0", "k": "#f8f9fa", CARDINAL: "#fbe9ec"}

    def box(x, y, w, h, lines, col, sizes=(13, 11.5)):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=tint[col], ec=col, lw=1.6, zorder=2))
        n = len(lines)
        for k, line in enumerate(lines):
            dy = (n - 1) / 2 - k
            ax.text(x, y + 0.31 * dy, line, ha="center", va="center", fontsize=sizes[0] if k == 0 else sizes[1],
                    color=col if k == 0 else "k", weight="bold" if k == 0 else None, zorder=3)

    arrow = lambda p, q, col=GRAY, ls="-": ax.annotate("", xy=q, xytext=p, zorder=1, arrowprops=dict(
        arrowstyle="-|>", color=col, lw=1.5, mutation_scale=15, shrinkA=2, shrinkB=2, linestyle=ls))
    y = 2.2
    xs = (0.95, 3.25, 5.75, 8.05, 9.85)
    box(xs[0], y, 1.5, 1.15, ["guess", "the orbitals"], GRAY)
    box(xs[1], y, 2.2, 1.15, ["average field", "from the clouds", "of the orbitals"], ORANGE)
    box(xs[2], y, 2.2, 1.15, ["solve", "one electron at a time:", "new orbitals"], TEAL)
    box(xs[3], y, 1.7, 1.15, ["compare", "same orbitals", "as before?"], "k")
    box(xs[4], y, 1.1, 1.15, ["done", "self-", "consistent"], CARDINAL)
    arrow((xs[0] + 0.75, y), (xs[1] - 1.1, y)); arrow((xs[1] + 1.1, y), (xs[2] - 1.1, y)); arrow((xs[2] + 1.1, y), (xs[3] - 0.85, y))
    arrow((xs[3] + 0.85, y), (xs[4] - 0.55, y), CARDINAL)
    ax.text(0.5 * (xs[3] + xs[4]) + 0.15, y + 0.2, "yes", ha="center", va="bottom", fontsize=12, color=CARDINAL)
    yb = 0.75                                                       # the way back: not yet the same, use the new orbitals
    ax.plot([xs[3], xs[3], xs[1]], [y - 0.575, yb, yb], color=GRAY, lw=1.5, zorder=1)
    arrow((xs[1], yb), (xs[1], y - 0.575))
    ax.text(0.5 * (xs[1] + xs[3]), yb - 0.1, "no: build the field again from the new orbitals", ha="center", va="top", fontsize=12, color=GRAY)
    fig.savefig(f"{OUT}/scf_loop.png", dpi=200)
    print("wrote", f"{OUT}/scf_loop.png")
    return fig, None


# ------------------------------------------------------------ the loop at work on helium: the orbital and the energy, cycle by cycle (animation)
@register
def scf_helium():
    from scipy.linalg import eigh_tridiagonal
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    dr = 0.01; r = np.arange(1, 3001) * dr
    off = -np.ones(len(r) - 1) / (2 * dr**2)
    J = np.zeros_like(r); Ps, Es = [], []
    for it in range(8):
        eps, u = eigh_tridiagonal(1 / dr**2 - 2 / r + J, off, select="i", select_range=(0, 0))
        P = u[:, 0] ** 2 / dr
        Jnew = (np.cumsum(P) - P / 2) * dr / r + (np.cumsum((P / r)[::-1])[::-1] - P / r / 2) * dr
        Es.append(27.2114 * (2 * (eps[0] - np.sum(P * J) * dr) + np.sum(P * Jnew) * dr))   # energy of the product, eV
        Ps.append(P); J = Jnew
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.4, 4.0), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.3})
    ax.plot(r, Ps[0], color=GRAY, lw=1.6, ls=(0, (5, 3)))
    ghost, = ax.plot([], [], color=TEAL, lw=1.4, alpha=0.35)
    line, = ax.plot([], [], color=TEAL, lw=2.8)
    label = ax.text(2.95, 1.42, "", fontsize=14, ha="right", va="top")
    ax.text(0.2, 1.52, "start: the orbital of He$^+$", fontsize=12.5, color=GRAY, ha="left", va="center")
    ax.set_xlim(0, 3); ax.set_ylim(0, 1.65); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("$r$ ($a_0$)", fontsize=13); ax.set_ylabel("$P(r)$ of the 1s orbital", fontsize=12.5); ax.tick_params(labelsize=12)
    bx.axhline(-79.01, color="k", lw=1.3, ls=(0, (5, 3))); bx.text(7.3, -79.01 + 0.08, "exact $-79.01$", ha="right", va="bottom", fontsize=12.5)
    bx.axhline(-77.87, color=ORANGE, lw=1.3, ls=(0, (5, 3))); bx.text(7.3, -77.87 + 0.08, "Hartree-Fock $-77.87$", ha="right", va="bottom", fontsize=12.5, color=ORANGE)
    trace, = bx.plot([], [], "-o", color=TEAL, lw=1.6, ms=7)
    bx.set_xlim(-0.4, 7.4); bx.set_ylim(-79.5, -74.3); bx.set_xticks(range(8)); bx.tick_params(labelsize=12)
    bx.set_xlabel("cycle", fontsize=13); bx.set_ylabel("energy of helium (eV)", fontsize=12.5)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.97, bottom=0.15)
    hold = 2                                                        # frames per cycle

    def update(f):
        k = min(f // hold, 7)
        line.set_data(r, Ps[k])
        ghost.set_data(r, Ps[k - 1] if k > 0 else Ps[0])
        trace.set_data(range(k + 1), Es[: k + 1])
        label.set_text(f"cycle {k}:  {Es[k]:.2f} eV")

    ani = FuncAnimation(fig, update, frames=8 * hold + 4, blit=False)
    update(8 * hold)
    return fig, ani
scf_helium.fps = 2


# ------------------------------------------------------------ helium in 1 to 6 Gaussians: more functions approach the Hartree-Fock limit, not the exact energy (still)
@register
def basis_limit():
    from scipy.linalg import eigh
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    # the best exponents for 1 to 6 Gaussians exp(-a r^2), found by minimizing the Hartree-Fock energy
    best = {1: [0.767], 2: [0.5321, 4.0978], 3: [0.3829, 1.9989, 13.6231], 4: [0.2976, 1.2399, 5.7689, 38.3549],
            5: [0.2446, 0.8741, 3.3186, 14.7644, 98.0783], 6: [0.2089, 0.6671, 2.2124, 7.9911, 35.174, 234.06]}
    Es = []
    for n in best:
        a = np.array(best[n]); p = a[:, None] + a[None, :]
        S = (np.pi / p) ** 1.5                                       # overlap
        h = 3 * a[:, None] * a[None, :] / p * S - 4 * np.pi / p      # kinetic energy and attraction to the nucleus
        g = 2 * np.pi**2.5 / (p[:, :, None, None] * p[None, None] * np.sqrt(p[:, :, None, None] + p[None, None]))
        J = np.zeros_like(S)
        for cycle in range(40):                                      # the loop: F c = eps S c with F = h + J
            c = eigh(h + J, S)[1][:, 0]
            J = np.einsum("mnls,l,s->mn", g, c, c)
        Es.append(27.2114 * (2 * c @ h @ c + c @ J @ c))
    hf, exact = -77.87, -79.01
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    ns = np.array(list(best))
    ax.axhline(hf, color=ORANGE, lw=1.6, ls=(0, (5, 3))); ax.axhline(exact, color="k", lw=1.6, ls=(0, (5, 3)))
    ax.text(0.75, hf - 0.1, "Hartree-Fock limit $-77.87$", ha="left", va="top", fontsize=13.5, color=ORANGE)
    ax.text(0.75, exact + 0.1, "exact $-79.01$", ha="left", va="bottom", fontsize=13.5)
    ax.plot(ns[1:], Es[1:], "-o", color=TEAL, lw=2, ms=9, zorder=3)
    ax.plot([1.42, 2], [-73.75, Es[1]], color=TEAL, lw=2, zorder=2)   # the line runs on, off the top, to the one-Gaussian point
    ax.annotate("", xy=(1, -73.55), xytext=(1, -74.3), arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.8, mutation_scale=16))
    ax.text(0.8, -74.4, f"${Es[0]:.2f}$", ha="left", va="top", fontsize=13, color=TEAL)
    for n, E in zip(ns[1:], Es[1:]):
        ax.text(n + 0.1, E + 0.14, f"${E:.2f}$", ha="left", va="bottom", fontsize=13, color=TEAL)
    ax.annotate("", xy=(6.55, exact), xytext=(6.55, hf), arrowprops=dict(arrowstyle="<->", color=CARDINAL, lw=1.7, shrinkA=0, shrinkB=0))
    ax.text(6.43, 0.5 * (hf + exact), "correlation\n1.14 eV", ha="right", va="center", fontsize=13.5, color=CARDINAL, linespacing=1.15)
    ax.set_xlim(0.7, 6.75); ax.set_ylim(-79.5, -73.5); ax.set_xticks(ns); ax.set_yticks([-79, -78, -77, -76, -75, -74])
    ax.tick_params(labelsize=12.5)
    ax.set_xlabel("number of Gaussians in the orbital", fontsize=13.5); ax.set_ylabel("energy of helium (eV)", fontsize=13.5)
    fig.subplots_adjust(left=0.125, right=0.985, top=0.975, bottom=0.135)
    fig.savefig(f"{OUT}/basis_limit.png", dpi=200)
    print("wrote", f"{OUT}/basis_limit.png", " ".join(f"{E:.3f}" for E in Es))
    return fig, None


# ------------------------------------------------------------ argon from Hartree-Fock: the radial distribution of all 18 electrons and of each shell (still; PySCF)
@register
def argon_shells():
    from pyscf import gto, scf
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    mol = gto.M(atom="Ar 0 0 0", basis="cc-pvqz", verbose=0)
    mf = scf.RHF(mol).run()
    r = np.linspace(1e-4, 3.6, 1800)
    pts = np.zeros((len(r), 3)); pts[:, 2] = r                      # a filled subshell is round, so one ray is enough
    mo = mol.eval_gto("GTOval_sph", pts) @ mf.mo_coeff[:, :9]       # the nine filled orbitals along the ray
    shells = (("$n = 1$", [0], GRAY), ("$n = 2$", [1, 2, 3, 4], TEAL), ("$n = 3$", [5, 6, 7, 8], PURPLE))
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    total = np.zeros_like(r)
    for (lab, idx, col), (xt, yt) in zip(shells, ((0.01, 22.2), (0.3, 9.0), (1.3, 2.3))):
        P = 4 * np.pi * r**2 * 2 * (mo[:, idx] ** 2).sum(axis=1)    # two electrons in each orbital
        total += P
        ax.fill_between(r, 0, P, color=col, alpha=0.22, lw=0); ax.plot(r, P, color=col, lw=2)
        ax.text(xt, yt, lab, ha="left" if xt < 0.1 else "center", va="center", fontsize=14.5, color=col)
    ax.plot(r, total, color="k", lw=2.6)
    ax.text(2.3, 3.2, "all 18 electrons", ha="left", va="center", fontsize=13.5)
    ax.set_xlim(0, 3.6); ax.set_ylim(0, 23.5); ax.set_yticks([])
    ax.spines["left"].set_visible(False); ax.tick_params(labelsize=12.5)
    ax.set_xlabel("$r$ ($a_0$)", fontsize=13); ax.set_ylabel("$P(r)$", fontsize=13)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.97, bottom=0.14)
    fig.savefig(f"{OUT}/argon_shells.png", dpi=200)
    print("wrote", f"{OUT}/argon_shells.png")
    return fig, None


# ------------------------------------------------------------ the C 1s photoelectron lines of ethyl trifluoroacetate: one orbital, four surroundings (still; measured positions, equal peaks drawn)
@register
def esca_shift():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    # vertical C 1s ionization energies in eV: Travnikova et al., J. Phys. Chem. A 123, 7619 (2019), Table 1
    lines = [(r"CF$_3$", 298.89), ("C=O", 295.79), (r"CH$_2$", 293.14), (r"CH$_3$", 291.47)]
    E = np.linspace(289.5, 301, 1400)
    I = sum(np.exp(-0.5 * ((E - e0) / 0.34) ** 2) for lab, e0 in lines)   # four carbons, one each: equal peaks
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.fill_between(E, 0, I, color=TEAL, alpha=0.2, lw=0); ax.plot(E, I, color=TEAL, lw=2.4)
    for lab, e0 in lines:
        ax.text(e0, 1.2, lab, ha="center", va="bottom", fontsize=15)
        ax.text(e0, 1.06, f"{e0:.1f}", ha="center", va="bottom", fontsize=12.5, color=GRAY)
    ax.text(295.2, 1.62, r"CF$_3$$-$CO$-$O$-$CH$_2$$-$CH$_3$", ha="center", va="center", fontsize=16)
    ax.set_xlim(301, 289.5); ax.set_ylim(0, 1.8); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xticks([300, 298, 296, 294, 292, 290]); ax.tick_params(labelsize=12.5)
    ax.set_xlabel("C 1s binding energy (eV)", fontsize=13)
    fig.subplots_adjust(left=0.04, right=0.97, top=0.98, bottom=0.15)
    fig.savefig(f"{OUT}/esca_shift.png", dpi=200)
    print("wrote", f"{OUT}/esca_shift.png")
    return fig, None


# ------------------------------------------------------------ Koopmans: Hartree-Fock orbital energies against measured binding energies of He, Ne and Ar (still)
@register
def koopmans():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    # (label, measured binding energy in eV, minus the Hartree-Fock orbital energy in eV, l)
    data = [("He 1s", 24.59, 24.98, "s"), ("Ne 1s", 870.2, 891.8, "s"), ("Ne 2s", 48.5, 52.5, "s"), ("Ne 2p", 21.6, 23.1, "p"),
            ("Ar 1s", 3205.9, 3227.5, "s"), ("Ar 2s", 326.3, 335.3, "s"), ("Ar 2p", 248.6, 260.4, "p"),
            ("Ar 3s", 29.2, 34.8, "s"), ("Ar 3p", 15.8, 16.1, "p")]
    col = {"s": TEAL, "p": PURPLE}
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    ax.plot([8, 6000], [8, 6000], color=GRAY, lw=1.4, ls=(0, (5, 3)), zorder=1)
    side = {"He 1s": "L", "Ne 2p": "R", "Ar 3p": "R", "Ar 3s": "L", "Ne 2s": "L", "Ar 2p": "R", "Ar 2s": "L", "Ne 1s": "L", "Ar 1s": "L"}
    for lab, exp, hf, l in data:
        ax.plot(exp, hf, "o", ms=9, color=col[l], zorder=2)
        left = side[lab] == "L"
        ax.text(exp * (0.84 if left else 1.2), hf * (1.12 if left else 0.9), lab, ha="right" if left else "left", va="center", fontsize=12.5, color=col[l])
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(8, 6000); ax.set_ylim(8, 6000)
    ax.set_xticks([10, 100, 1000]); ax.set_xticklabels(["10", "100", "1000"]); ax.set_yticks([10, 100, 1000]); ax.set_yticklabels(["10", "100", "1000"])
    ax.tick_params(labelsize=12.5)
    ax.set_xlabel("measured binding energy (eV)", fontsize=13); ax.set_ylabel(r"$-\varepsilon$ from Hartree-Fock (eV)", fontsize=13)
    fig.subplots_adjust(left=0.14, right=0.97, top=0.97, bottom=0.12)
    fig.savefig(f"{OUT}/koopmans.png", dpi=200)
    print("wrote", f"{OUT}/koopmans.png")
    return fig, None


# ------------------------------------------------------------ helium: where electron 2 is found once electron 1 is known to be at one place; Hartree-Fock, a correlated function, their difference (still)
@register
def coulomb_hole():
    from scipy.linalg import eigh_tridiagonal
    from matplotlib.colors import LinearSegmentedColormap
    dr = 0.01; r = np.arange(1, 3001) * dr
    off = -np.ones(len(r) - 1) / (2 * dr**2)
    J = np.zeros_like(r)
    for it in range(14):                                            # the Hartree-Fock orbital, as in mean_field_helium
        eps, u = eigh_tridiagonal(1 / dr**2 - 2 / r + J, off, select="i", select_range=(0, 0))
        P = u[:, 0] ** 2 / dr
        J = (np.cumsum(P) - P / 2) * dr / r + (np.cumsum((P / r)[::-1])[::-1] - P / r / 2) * dr
    x1 = 0.6                                                        # electron 1 sits on the x axis at 0.6 bohr
    x = np.linspace(-1.6, 1.6, 211)
    X, Y = np.meshgrid(x, x, indexing="ij")
    R2 = np.sqrt(X**2 + Y**2) + 1e-9
    hf = np.interp(R2, r, P / r**2) / (4 * np.pi)                   # |phi(r2)|^2: the same whatever electron 1 does
    # a correlated wavefunction: exp(-zeta (r1 + r2)) (1 + c r12), zeta = 1.849, c = 0.364, energy -78.68 eV
    zeta, c = 1.849, 0.364
    rr = np.linspace(1e-3, 9, 600); th = np.linspace(0, np.pi, 241)
    RR, TH = np.meshgrid(rr, th, indexing="ij")
    f = np.exp(-2 * zeta * RR) * (1 + c * np.sqrt(RR**2 + x1**2 - 2 * RR * x1 * np.cos(TH))) ** 2
    norm = 2 * np.pi * np.trapezoid(np.trapezoid(f * np.sin(TH), th, axis=1) * rr**2, rr)   # so that it integrates to 1 over all space
    co = np.exp(-2 * zeta * R2) * (1 + c * np.sqrt((X - x1) ** 2 + Y**2)) ** 2 / norm
    panels = [(hf, ORANGE, "Hartree-Fock"), (co, "#343a40", "with correlation")]
    fig = plt.figure(figsize=(7.8, 3.05))
    top = max(hf.max(), co.max())
    for j in range(3):
        ax = fig.add_axes([0.06 + 0.32 * j, 0.2, 0.26, 0.26 * 7.8 / 3.05])
        if j < 2:
            rho, col, lab = panels[j]
            ax.contourf(x, x, rho.T, levels=np.linspace(0, top, 15), cmap=LinearSegmentedColormap.from_list("w", ["#ffffff", col]))
        else:
            col, lab = "k", "difference"
            d = co - hf; m = np.abs(d).max()
            ax.contourf(x, x, d.T, levels=np.linspace(-m, m, 16), cmap=LinearSegmentedColormap.from_list("d", [CARDINAL, "#ffffff", TEAL]))
        ax.plot(0, 0, "+", color="k", ms=11, mew=1.8); ax.plot(x1, 0, "o", color="k", ms=7)
        if j == 0:
            ax.annotate("electron 1", xy=(x1, 0), xytext=(0.7, 1.05), fontsize=12.5, ha="center",
                        arrowprops=dict(arrowstyle="-", color="k", lw=0.9, shrinkB=4))
            ax.annotate("nucleus", xy=(0, 0), xytext=(-0.85, 1.05), fontsize=12.5, ha="center",
                        arrowprops=dict(arrowstyle="-", color="k", lw=0.9, shrinkB=5))
        ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1]); ax.tick_params(labelsize=11.5, length=3)
        ax.set_aspect("equal"); ax.set_xlabel("$x$ ($a_0$)", fontsize=12.5, labelpad=1)
        fig.text(0.06 + 0.32 * j + 0.13, 0.885, lab, ha="center", va="bottom", fontsize=14, color=ORANGE if j == 0 else col)
    fig.savefig(f"{OUT}/coulomb_hole.png", dpi=200)
    print("wrote", f"{OUT}/coulomb_hole.png")
    return fig, None

# ------------------------------------------------------------ helium, step by step: fixed product, one adjusted exponential, Hartree-Fock, exact (still)
@register
def helium_ladder():
    steps = [("He$^+$\norbitals", -74.83, GRAY), ("one\nexponential", -77.49, TEAL), ("Hartree-\nFock", -77.87, ORANGE), ("exact", -79.01, "k")]
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    for j, (name, E, col) in enumerate(steps):
        x0 = 1.5 * j
        ax.hlines(E, x0 + 0.1, x0 + 1.1, color=col, lw=3.4)
        ax.text(x0 + 0.6, E + 0.13, f"${E:.2f}$", ha="center", va="bottom", fontsize=13.5, color=col)
        ax.text(x0 + 0.6, -73.75, name, ha="center", va="center", fontsize=13, color=col, linespacing=1.15)
    ax.plot([4.1, 6.15], [-77.87, -77.87], color=ORANGE, lw=1, ls=":"); ax.plot([5.6, 6.15], [-79.01, -79.01], color="k", lw=1, ls=":")
    ax.annotate("", xy=(6.0, -79.01), xytext=(6.0, -77.87), arrowprops=dict(arrowstyle="<->", color=CARDINAL, lw=1.6, shrinkA=0, shrinkB=0))
    ax.text(6.12, -78.44, "correlation\n1.14 eV", ha="left", va="center", fontsize=13, color=CARDINAL)
    ax.set_xlim(-0.5, 7.9); ax.set_ylim(-79.5, -73.2)
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.set_xticks([]); ax.set_yticks([-79, -78, -77, -76, -75]); ax.tick_params(labelsize=12)
    ax.set_ylabel("energy of helium (eV)", fontsize=13)
    fig.subplots_adjust(left=0.12, right=0.99, top=0.98, bottom=0.03)
    fig.savefig(f"{OUT}/helium_ladder.png", dpi=200)
    print("wrote", f"{OUT}/helium_ladder.png")
    return fig, None


# ============================================================ lecture 7.3: the chemical bond
# H2+ from two 1s orbitals, atomic units, with the standard integrals: overlap S = e^-R (1 + R + R^2/3),
# j = (1 - (1 + R) e^-2R)/R (the electron of atom A attracted by nucleus B), k = (1 + R) e^-R.
# alpha = -1/2 - j + 1/R, beta = -S/2 - k + S/R (both include the repulsion 1/R of the nuclei), E = (alpha +- beta)/(1 +- S).
# The bonding curve has its minimum at R = 2.49 a0, 1.76 eV below H + H+; the true values are 2.00 a0 and 2.79 eV.
# Colours: the bonding orbital and its level TEAL, the antibonding ORANGE, atomic orbitals GRAY, exact black.

# ------------------------------------------------------------ H2+ along the bond axis: the two atomic orbitals, their sum and difference, and the densities (still)
@register
def h2plus_orbitals():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    R = 2.0
    S = np.exp(-R) * (1 + R + R**2 / 3)
    z = np.linspace(-4.5, 4.5, 901)
    a, b = np.exp(-np.abs(z + R / 2)) / np.sqrt(np.pi), np.exp(-np.abs(z - R / 2)) / np.sqrt(np.pi)
    g, u = (a + b) / np.sqrt(2 * (1 + S)), (a - b) / np.sqrt(2 * (1 - S))
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 4.6), sharex=True, gridspec_kw={"hspace": 0.14, "wspace": 0.08})
    for col, (psi, c, name) in enumerate(((g, TEAL, r"$1s_A + 1s_B$"), (u, ORANGE, r"$1s_A - 1s_B$"))):
        ax, bx = axes[0, col], axes[1, col]
        ax.plot(z, a, color=GRAY, lw=1.4, ls=(0, (5, 3))); ax.plot(z, b if col == 0 else -b, color=GRAY, lw=1.4, ls=(0, (5, 3)))
        ax.axhline(0, color=GRAY, lw=0.8)
        ax.plot(z, psi, color=c, lw=2.6)
        ax.set_ylim(-0.75, 0.75); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.text(-4.4, 0.62, name, fontsize=14, color=c, ha="left", va="center")
        bx.plot(z, 0.5 * (a**2 + b**2), color=GRAY, lw=1.4, ls=(0, (5, 3)))
        bx.fill_between(z, 0, psi**2, color=c, alpha=0.2, lw=0); bx.plot(z, psi**2, color=c, lw=2.6)
        bx.set_ylim(0, 0.52); bx.set_yticks([]); bx.spines["left"].set_visible(False)
        bx.set_xticks([-R / 2, R / 2]); bx.set_xticklabels(["A", "B"]); bx.tick_params(labelsize=13)
        for xx in (-R / 2, R / 2):
            ax.plot(xx, 0, "o", color="k", ms=5); bx.plot(xx, 0, "o", color="k", ms=5, clip_on=False)
    axes[0, 0].set_ylabel(r"$\psi$", fontsize=14); axes[1, 0].set_ylabel(r"$|\psi|^2$", fontsize=14)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.97, bottom=0.1)
    fig.savefig(f"{OUT}/h2plus_orbitals.png", dpi=200)
    print("wrote", f"{OUT}/h2plus_orbitals.png")
    return fig, None


# ------------------------------------------------------------ H2+: the energy against the distance between the nuclei, bonding and antibonding, with the exact curve (still)
@register
def h2plus_curve():
    from pyscf import gto, scf
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    R = np.linspace(0.9, 8, 1421)
    S = np.exp(-R) * (1 + R + R**2 / 3); j = (1 - (1 + R) * np.exp(-2 * R)) / R; k = (1 + R) * np.exp(-R)
    alpha, beta = -0.5 - j + 1 / R, -0.5 * S - k + S / R
    Ep, Em = 27.2114 * ((alpha + beta) / (1 + S) + 0.5), 27.2114 * ((alpha - beta) / (1 - S) + 0.5)   # eV, from H + H+
    Rx = np.concatenate([np.linspace(1.0, 3.0, 21), np.linspace(3.25, 8, 20)]); Ex = []
    for r in Rx:                                                    # one electron: Hartree-Fock in a large basis is exact
        mol = gto.M(atom=f"H 0 0 0; H 0 0 {r}", unit="bohr", basis="aug-cc-pvtz", charge=1, spin=1, verbose=0)
        Ex.append(27.2114 * (scf.UHF(mol).run().e_tot + 0.5))
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    ax.axhline(0, color=GRAY, lw=1, ls=":")
    ax.plot(Rx, Ex, color="k", lw=1.8, ls=(0, (5, 3)))
    ax.plot(R, Em, color=ORANGE, lw=2.6); ax.plot(R, Ep, color=TEAL, lw=2.6)
    i = Ep.argmin()
    ax.plot(R[i], Ep[i], "o", color=TEAL, ms=7); ax.plot(2.0, -2.79, "o", color="k", ms=7)
    ax.text(2.95, -0.2, f"2.49 $a_0$\n${Ep[i]:.2f}$ eV", fontsize=12.5, color=TEAL, ha="left", va="top", linespacing=1.15)
    ax.text(2.0, -2.95, "exact: 2.00 $a_0$, $-2.79$ eV", fontsize=12.5, ha="left", va="top")
    ax.text(3.0, 3.0, "antibonding", fontsize=13, color=ORANGE, ha="left"); ax.text(5.3, -1.45, "bonding", fontsize=13, color=TEAL, ha="left")
    ax.text(7.9, 0.12, "H + H$^+$", fontsize=12.5, color=GRAY, ha="right", va="bottom")
    ax.set_xlim(0.8, 8); ax.set_ylim(-3.7, 6); ax.tick_params(labelsize=12)
    ax.set_xlabel("distance between the nuclei $R$ ($a_0$)", fontsize=13); ax.set_ylabel("energy (eV)", fontsize=13)
    fig.subplots_adjust(left=0.11, right=0.98, top=0.97, bottom=0.13)
    fig.savefig(f"{OUT}/h2plus_curve.png", dpi=200)
    print("wrote", f"{OUT}/h2plus_curve.png")
    return fig, None


# ------------------------------------------------------------ filling the two molecular orbitals: H2+, H2, He2+, He2 (still)
@register
def mo_ladders():
    cases = [("H$_2^+$", 1, 0, "2.79 eV"), ("H$_2$", 2, 0, "4.75 eV"), ("He$_2^+$", 2, 1, "2.47 eV"), ("He$_2$", 2, 2, "not bound")]
    fig, ax = plt.subplots(figsize=(9.6, 3.9))
    yb, ya = 0.0, 2.3                                               # bonding and antibonding levels (schematic)
    for j, (name, nb, na, De) in enumerate(cases):
        x0 = 2.5 * j
        ax.hlines(yb, x0, x0 + 1.3, color=TEAL, lw=3.2); ax.hlines(ya, x0, x0 + 1.3, color=ORANGE, lw=3.2)
        for y, n in ((yb, nb), (ya, na)):
            for k in range(n):                                      # one arrow for each electron, up then down
                xa = x0 + 0.65 + (0.18 if n == 2 else 0) * (2 * k - 1)
                up = k == 0
                ax.annotate("", xy=(xa, y + (0.5 if up else -0.5)), xytext=(xa, y - (0.5 if up else -0.5)),
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=1.8, mutation_scale=15, shrinkA=0, shrinkB=0))
        order = (nb - na) / 2
        ax.text(x0 + 0.65, 3.75, name, ha="center", va="center", fontsize=15)
        ax.text(x0 + 0.65, -1.25, "bond order " + ("1/2" if order == 0.5 else f"{order:.0f}"), ha="center", va="center", fontsize=13)
        ax.text(x0 + 0.65, -1.85, De, ha="center", va="center", fontsize=13, color=GRAY)
    ax.text(-0.25, yb, r"$\sigma$", ha="right", va="center", fontsize=16, color=TEAL)
    ax.text(-0.25, ya, r"$\sigma^*$", ha="right", va="center", fontsize=16, color=ORANGE)
    ax.set_xlim(-0.9, 9.2); ax.set_ylim(-2.3, 4.2); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/mo_ladders.png", dpi=200)
    print("wrote", f"{OUT}/mo_ladders.png")
    return fig, None


# ------------------------------------------------------------ pulling H2 apart: one determinant against the exact energy (still)
@register
def h2_dissociation():
    from pyscf import gto, scf, fci
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    R = np.concatenate([np.linspace(0.8, 3.0, 23), np.linspace(3.3, 9, 20)])
    hf, ex = [], []
    for r in R:
        mol = gto.M(atom=f"H 0 0 0; H 0 0 {r}", unit="bohr", basis="cc-pvtz", verbose=0)
        mf = scf.RHF(mol).run()
        hf.append(27.2114 * (mf.e_tot + 1)); ex.append(27.2114 * (fci.FCI(mf).kernel()[0] + 1))   # eV, from two H atoms
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    ax.axhline(0, color=GRAY, lw=1, ls=":")
    ax.plot(R, ex, color="k", lw=2.6); ax.plot(R, hf, color=ORANGE, lw=2.6)
    ax.text(8.9, 3.4, "one determinant\n(Hartree-Fock)", fontsize=12.5, color=ORANGE, ha="right", va="top", linespacing=1.15)
    ax.text(5.2, -0.3, "exact", fontsize=13, ha="left", va="top")
    ax.text(8.9, 0.12, "H + H", fontsize=12.5, color=GRAY, ha="right", va="bottom")
    ax.set_xlim(0.7, 9); ax.set_ylim(-5.3, 7); ax.tick_params(labelsize=12)
    ax.set_xlabel("distance between the nuclei $R$ ($a_0$)", fontsize=13); ax.set_ylabel("energy (eV)", fontsize=13)
    fig.subplots_adjust(left=0.11, right=0.98, top=0.97, bottom=0.13)
    fig.savefig(f"{OUT}/h2_dissociation.png", dpi=200)
    print("wrote", f"{OUT}/h2_dissociation.png")
    return fig, None


# ------------------------------------------------------------ the bond of H2, HF and LiH: the two atomic levels, the two molecular orbitals, and where the bonding pair sits (still; extended Huckel data)
# ch07/data is read relative to the page (ch07/) or the repo root, so the same body runs in both places
@register
def polar_bonds():
    import os, json
    from math import factorial
    from matplotlib.colors import LinearSegmentedColormap
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    mols = {m["key"]: m for m in json.load(open(f"{DATA}/diatomics.json"))}
    radial = lambda n, zeta, r: (2 * zeta)**(n + 0.5) / np.sqrt(factorial(2 * n)) * r**(n - 1) * np.exp(-zeta * r)
    cloud = LinearSegmentedColormap.from_list("cloud", ["white", TEAL])
    fig = plt.figure(figsize=(7.8, 4.7))
    # (molecule, the shell of each atom that makes the bond, heading)
    cases = [("H2", "s", "s", r"H$_2$"), ("HF", "s", "p", "HF"), ("LiH", "s", "s", "LiH")]
    for j, (key, shA, shB, title) in enumerate(cases):
        m = mols[key]
        A, B = m["atoms"]
        bond = [o for o in m["mos"] if o["type"] == "s" and o["kind"] == "b"][0]
        anti = [o for o in m["mos"] if o["type"] == "s" and o["kind"] == "a"][-1]
        ax = fig.add_axes([0.085 + 0.31 * j, 0.42, 0.27, 0.50])
        for atom, sh, x0, x1 in ((A, shA, 0, 2), (B, shB, 5, 3)):
            E0 = atom["shells"][sh]["E"]
            ax.hlines(E0, min(x0, x0 + 1), max(x0, x0 + 1), color=GRAY, lw=3.5)
            ax.text(x0 + (0.95 if x0 == 0 else 0.05), E0 + 0.7, f"{atom['symbol']} {atom['shells'][sh]['n']}{sh}", ha="right" if x0 == 0 else "left", va="bottom", fontsize=13)
            for mo in (bond, anti):
                ax.plot([x0 + (1 if x0 == 0 else 0), x1], [E0, mo["E"]], color=GRAY, lw=1, ls=(0, (4, 3)))
        ax.hlines(bond["E"], 2, 3, color=TEAL, lw=4); ax.hlines(anti["E"], 2, 3, color=ORANGE, lw=4)
        ax.text(3.18, bond["E"] - 0.2, r"$\sigma$", ha="left", va="top", fontsize=14, color=TEAL)
        ax.text(3.18, anti["E"] + 0.2, r"$\sigma^*$", ha="left", va="bottom", fontsize=14, color=ORANGE)
        for d, up in ((-0.17, True), (0.17, False)):
            ax.annotate("", xy=(2.5 + d, bond["E"] + (1.25 if up else -1.25)), xytext=(2.5 + d, bond["E"] - (1.25 if up else -1.25)),
                        arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5, mutation_scale=12, shrinkA=0, shrinkB=0))
        ax.set_xlim(-0.75, 6.75); ax.set_ylim(-21.5, 7.5); ax.set_xticks([])
        ax.set_yticks([-20, -15, -10, -5, 0, 5]); ax.tick_params(labelsize=11, labelleft=(j == 0))
        for side in ("top", "right", "bottom"):
            ax.spines[side].set_visible(False)
        if j == 0:
            ax.set_ylabel("energy (eV)", fontsize=12.5)
        ax.set_title(title, fontsize=16, pad=6)
        # the bonding orbital squared, on a plane through the nuclei; the same length scale in the three panels
        ax2 = fig.add_axes([0.085 + 0.31 * j, 0.03, 0.27, 0.33])
        R = m["R"] / 0.529177
        z, x = np.meshgrid(np.linspace(R / 2 - 4.4, R / 2 + 4.4, 240), np.linspace(-2.75, 2.75, 150))
        psi = 0 * z
        for (at, sh), c in zip(m["basis"]["s"], bond["c"]):
            s = m["atoms"][at]["shells"][sh]
            dz = z - at * R
            r = np.sqrt(x**2 + dz**2) + 1e-9
            psi = psi + c * radial(s["n"], s["zeta"], r) * (0.28209479 if sh == "s" else 0.48860251 * dz / r)
        dens = psi**2
        ax2.contourf(z, x, dens, levels=np.linspace(0.05, 1, 9) * np.quantile(dens, 0.992), cmap=cloud, extend="max")
        ax2.plot([0, R], [0, 0], "o", color="k", ms=4)
        ax2.text(0, -2.3, A["symbol"], ha="center", va="center", fontsize=13)
        ax2.text(R, -2.3, B["symbol"], ha="center", va="center", fontsize=13)
        ax2.set_aspect("equal"); ax2.axis("off")
    fig.savefig(f"{OUT}/polar_bonds.png", dpi=200)
    print("wrote", f"{OUT}/polar_bonds.png")
    return fig, None


# ============================================================ lecture 7.4: molecular orbitals of larger molecules
# Colours: a positive lobe TEAL and a negative lobe ORANGE (as in chapter 5); bonding levels TEAL, antibonding ORANGE,
# nonbonding or atomic GRAY; pi levels PURPLE where sigma and pi are told apart.

# ------------------------------------------------------------ how two atomic orbitals overlap: s with s, p with p head-on (sigma), p with p side by side (pi) (schematic still)
@register
def overlap_types():
    from matplotlib.patches import Ellipse, Circle
    fig, ax = plt.subplots(figsize=(9.6, 3.6))
    lobe = lambda x, y, w, h, col: ax.add_patch(Ellipse((x, y), w, h, fc=col, ec=col, alpha=0.55, lw=1.2))
    rows = {"bonding": 2.0, "antibonding": 0.0}
    for name, y in rows.items():
        sgn = 1 if name == "bonding" else -1
        cA, cB = TEAL, (TEAL if sgn > 0 else ORANGE)
        # s + s
        ax.add_patch(Circle((0.55, y), 0.42, fc=cA, ec=cA, alpha=0.55)); ax.add_patch(Circle((1.25, y), 0.42, fc=cB, ec=cB, alpha=0.55))
        # p + p head-on: lobes along the bond; the inner lobes face each other
        for xc, inner, outer in ((3.55, TEAL, ORANGE), (5.0, (TEAL if sgn > 0 else ORANGE), (ORANGE if sgn > 0 else TEAL))):
            d = 1 if xc < 4 else -1
            lobe(xc + 0.33 * d, y, 0.62, 0.42, inner); lobe(xc - 0.33 * d, y, 0.62, 0.42, outer)
        # p + p side by side: lobes above and below the bond
        for xc, top in ((7.45, TEAL), (8.25, (TEAL if sgn > 0 else ORANGE))):
            bot = ORANGE if top == TEAL else TEAL
            lobe(xc, y + 0.36, 0.44, 0.66, top); lobe(xc, y - 0.36, 0.44, 0.66, bot)
        for x0, x1 in ((0.55, 1.25), (3.55, 5.0), (7.45, 8.25)):
            ax.plot([x0, x1], [y, y], color="k", lw=0.8, zorder=0); ax.plot([x0, x1], [y, y], "o", color="k", ms=3.5)
        ax.text(-0.35, y, name, ha="right", va="center", fontsize=13, color=TEAL if sgn > 0 else ORANGE)
    for x, lab in ((0.9, r"$s + s$:  $\sigma$"), (4.28, r"$p_z + p_z$:  $\sigma$"), (7.85, r"$p_x + p_x$:  $\pi$")):
        ax.text(x, 3.15, lab, ha="center", va="center", fontsize=14)
    ax.set_xlim(-2.2, 9.2); ax.set_ylim(-0.95, 3.5); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/overlap_types.png", dpi=200)
    print("wrote", f"{OUT}/overlap_types.png")
    return fig, None


# ------------------------------------------------------------ valence molecular orbitals of N2 and O2, filled (schematic still)
@register
def diatomic_mo():
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    # (name, height, number of degenerate orbitals, kind); N2 has pi below sigma(2p), O2 the reverse
    orders = {"N$_2$": [(r"$\sigma_{2s}$", 0.0, 1, "b"), (r"$\sigma^*_{2s}$", 1.0, 1, "a"), (r"$\pi_{2p}$", 2.3, 2, "b"),
                         (r"$\sigma_{2p}$", 2.9, 1, "b"), (r"$\pi^*_{2p}$", 4.2, 2, "a"), (r"$\sigma^*_{2p}$", 5.2, 1, "a")],
              "O$_2$": [(r"$\sigma_{2s}$", 0.0, 1, "b"), (r"$\sigma^*_{2s}$", 1.0, 1, "a"), (r"$\sigma_{2p}$", 2.2, 1, "b"),
                         (r"$\pi_{2p}$", 2.8, 2, "b"), (r"$\pi^*_{2p}$", 4.2, 2, "a"), (r"$\sigma^*_{2p}$", 5.2, 1, "a")]}
    nel = {"N$_2$": 10, "O$_2$": 12}
    for j, (mol, levels) in enumerate(orders.items()):
        x0 = 4.6 * j; left = nel[mol]
        for name, y, deg, kind in levels:
            col = TEAL if kind == "b" else ORANGE
            n_here = min(left, 2 * deg); left -= n_here
            for d in range(deg):
                xa = x0 + (0.0 if deg == 1 else (-0.6 + 1.2 * d)); xc = xa + 0.5
                ax.hlines(y, xa, xa + 1.0, color=col, lw=3)
                # Hund: one electron in each degenerate orbital first, then pair
                n = (1 if n_here > d else 0) + (1 if n_here > deg + d else 0)
                for k in range(n):
                    xe = xc + (0.16 if n == 2 else 0) * (2 * k - 1); up = k == 0
                    ax.annotate("", xy=(xe, y + (0.3 if up else -0.3)), xytext=(xe, y - (0.3 if up else -0.3)),
                                arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5, mutation_scale=12, shrinkA=0, shrinkB=0))
            ax.text(x0 + 2.0, y, name, ha="left", va="center", fontsize=13.5, color=col)
        ax.text(x0 + 0.5, 6.1, mol, ha="center", va="center", fontsize=16)
    ax.set_xlim(-1.2, 8.2); ax.set_ylim(-0.6, 6.5); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/diatomic_mo.png", dpi=200)
    print("wrote", f"{OUT}/diatomic_mo.png")
    return fig, None


# ------------------------------------------------------------ B2 to Ne2: the six valence levels of each with their electrons, and the measured bond energy below (still; order of the levels from the extended Huckel data, heights schematic)
@register
def diatomic_row():
    import os, json
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    mols = {m["key"]: m for m in json.load(open(f"{DATA}/diatomics.json"))}
    tex = lambda s: "$" + s.replace("σ", r"\sigma").replace("π", r"\pi").replace("*", "^*") + "$"
    keys = ["B2", "C2", "N2", "O2", "F2", "Ne2"]
    pitch = 2.3
    fig = plt.figure(figsize=(9.0, 4.6))
    ax = fig.add_axes([0.075, 0.33, 0.915, 0.66]); ax.axis("off")
    axb = fig.add_axes([0.075, 0.07, 0.915, 0.19])
    where = []                                            # height of each orbital in each ladder, by label
    for j, key in enumerate(keys):
        m, x0, left = mols[key], pitch * j, mols[key]["electrons"]
        nb = na = 0
        where.append({o["label"]: r for r, o in enumerate(m["mos"])})
        for r, o in enumerate(m["mos"]):
            pi = o["type"] == "p"
            col = TEAL if o["kind"] == "b" else ORANGE
            n_here = min(left, 4 if pi else 2); left -= n_here
            nb += n_here * (o["kind"] == "b"); na += n_here * (o["kind"] == "a")
            centers = (x0 - 0.46, x0 + 0.46) if pi else (x0,)
            for b, xc in enumerate(centers):
                ax.hlines(r, xc - 0.34, xc + 0.34, color=col, lw=3.2)
                n = (1 if n_here > b else 0) + (1 if n_here > len(centers) + b else 0)     # Hund: one in each first
                for k in range(n):
                    xe = xc + (0.13 if n == 2 else 0) * (2 * k - 1)
                    up = k == 0
                    ax.annotate("", xy=(xe, r + (0.3 if up else -0.3)), xytext=(xe, r - (0.3 if up else -0.3)),
                                arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4, mutation_scale=11, shrinkA=0, shrinkB=0))
            if j == 0:
                ax.text(x0 - 1.0, r, tex(o["label"]), ha="right", va="center", fontsize=13, color=col)
            if j == len(keys) - 1:
                ax.text(x0 + 1.0, r, tex(o["label"]), ha="left", va="center", fontsize=13, color=col)
        if j:                                             # the same orbital in neighbouring molecules, joined
            for label, r in where[j].items():
                ax.plot([x0 - pitch + 0.88, x0 - 0.88], [where[j - 1][label], r], color="#adb5bd", lw=0.9, ls=":", zorder=0)
        order = (nb - na) / 2
        ax.text(x0, 6.05, key[:-1] + "$_2$", ha="center", va="center", fontsize=16)
        ax.text(x0, -1.0, f"{order:.0f}", ha="center", va="center", fontsize=15, fontweight="bold")
        if j == 0:
            ax.text(x0 - 1.0, -1.0, "bond order", ha="right", va="center", fontsize=12.5)
        length, energy = m["measured"]["0"]
        axb.bar(x0, energy, width=1.25, color=TEAL, alpha=0.85)
        axb.text(x0, energy + 0.35, f"{energy:.1f} eV" if energy else "no bond", ha="center", va="bottom", fontsize=12)
        if length:
            axb.text(x0, -1.0, f"{length} pm", ha="center", va="top", fontsize=12, color=GRAY)
    for a in (ax, axb):
        a.set_xlim(-1.9, pitch * (len(keys) - 1) + 1.9)
    ax.set_ylim(-1.35, 6.5)
    axb.set_ylim(0, 13); axb.set_xticks([]); axb.set_yticks([0, 5, 10]); axb.tick_params(labelsize=10.5)
    for side in ("top", "right"):
        axb.spines[side].set_visible(False)
    axb.set_ylabel("bond energy (eV)", fontsize=11)
    fig.savefig(f"{OUT}/diatomic_row.png", dpi=200)
    print("wrote", f"{OUT}/diatomic_row.png")
    return fig, None


# ------------------------------------------------------------ hydrogen fluoride: the atomic levels of H and F, the molecular orbitals with their electrons, and the bonding and antibonding orbital drawn out (still; extended Huckel data)
@register
def hf_mo():
    import os, json
    from math import factorial
    from matplotlib.colors import LinearSegmentedColormap
    key, shown = "HF", ("σ", "σ*")                       # the molecule, and the two orbitals drawn at the right
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    m = {mol["key"]: mol for mol in json.load(open(f"{DATA}/diatomics.json"))}[key]
    tex = lambda s: "$" + s.replace("σ", r"\sigma").replace("π", r"\pi").replace("*", "^*") + "$" if s[0] in "σπ" else s
    radial = lambda n, zeta, r: (2 * zeta)**(n + 0.5) / np.sqrt(factorial(2 * n)) * r**(n - 1) * np.exp(-zeta * r)
    lobes = LinearSegmentedColormap.from_list("lobes", [ORANGE, "white", TEAL])
    colour = {"b": TEAL, "a": ORANGE, "n": GRAY}
    # heights keep the order of the levels, not their spacing: every gap is drawn between 0.62 and 1
    energies = sorted([s["E"] for a in m["atoms"] for s in a["shells"].values()] + [o["E"] for o in m["mos"]])
    levels = [energies[0]]
    for e in energies:
        if e - levels[-1] > 0.03:
            levels.append(e)
    pos = [0.0]
    for lo, hi in zip(levels, levels[1:]):
        pos.append(pos[-1] + min(1.0, max(0.62, 0.15 * (hi - lo))))
    yof = lambda E: pos[int(np.argmin([abs(E - l) for l in levels]))]
    fig = plt.figure(figsize=(8.2, 4.3))
    ax = fig.add_axes([0.0, 0.01, 0.60, 0.98]); ax.axis("off")
    XA, XM, XB, top = 0.0, 3.1, 6.2, pos[-1] + 0.75
    edge = [{}, {}]
    for at, atom in enumerate(m["atoms"]):                # the atomic levels at the sides
        xc, d = (XA, XB)[at], (-1, 1)[at]
        ax.text(xc, top, atom["symbol"], ha="center", va="center", fontsize=17, fontweight="bold")
        for sh, s in atom["shells"].items():
            y, half = yof(s["E"]), (0.72 if sh == "p" else 0.36)
            for off in ((-0.5, 0, 0.5) if sh == "p" else (0,)):
                ax.hlines(y, xc + off - (0.19 if sh == "p" else 0.36), xc + off + (0.19 if sh == "p" else 0.36), color="#adb5bd", lw=4.5)
            edge[at][sh] = (xc - d * (half + 0.08), y)
            ax.text(xc + d * (half + 0.16), y + 0.03, f"{s['n']}{sh}", ha="left" if at else "right", va="bottom", fontsize=13.5)
            ax.text(xc + d * (half + 0.16), y - 0.06, f"{s['E']:.1f} eV".replace("-", "−"), ha="left" if at else "right", va="top", fontsize=10.5, color=GRAY)
    ax.text(XM, top, "".join(f"$_{c}$" if c.isdigit() else c for c in key), ha="center", va="center", fontsize=17, fontweight="bold")
    left, ys = m["electrons"], [yof(o["E"]) for o in m["mos"]]
    for i, o in enumerate(m["mos"]):                      # the molecular orbitals, filled from the bottom
        y, col, pi = ys[i], colour[o["kind"]], o["type"] == "p"
        n_here = min(left, 4 if pi else 2); left -= n_here
        centers, w = ((XM - 0.74, XM + 0.74), 0.36) if pi else ((XM,), 0.46)
        for (at, sh), g in zip(m["basis"][o["type"]], o["gross"]):   # a darker line for a larger share
            if g > 0.07:
                x1 = centers[0] - w - 0.08 if at == 0 else (centers[-1] + w + 0.08 if pi else XM + 1.45)
                ax.plot([edge[at][sh][0], x1], [edge[at][sh][1], y], color="#495057", lw=1, ls=(0, (4, 3)), alpha=0.2 + 0.8 * min(1, g), zorder=0)
        for b, xc in enumerate(centers):
            ax.hlines(y, xc - w, xc + w, color=col, lw=4.5)
            n = (1 if n_here > b else 0) + (1 if n_here > len(centers) + b else 0)
            for k in range(n):
                xe, up = xc + (0.13 if n == 2 else 0) * (2 * k - 1), k == 0
                ax.annotate("", xy=(xe, y + (0.25 if up else -0.25)), xytext=(xe, y - (0.25 if up else -0.25)),
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4, mutation_scale=11, shrinkA=0, shrinkB=0))
        twin = any(j != i and other["type"] != o["type"] and abs(ys[j] - y) < 0.3 for j, other in enumerate(m["mos"]))
        lx, ha = ((XM - 1.25, "right") if not pi else (XM + 1.25, "left")) if twin else ((XM, "center") if pi else (XM + 0.56, "left"))
        if pi and not twin and o["label"][0] not in "σπ":     # a p orbital kept by one atom: its name goes on the other side
            lx, ha = (XM - 1.2, "right") if o["shareB"] > 0.5 else (XM + 1.2, "left")
        ax.text(lx, y + (0.2 if twin else 0), tex(o["label"]), ha=ha, va="center", fontsize=13.5, color=col,
                bbox=dict(fc="white", ec="none", pad=0.6))
    ax.set_xlim(-2.5, 8.4); ax.set_ylim(-0.55, top + 0.4)
    # two of the orbitals on a plane through the nuclei
    R = m["R"] / 0.529177
    pads = [max(3.8, min(7.0, 7.5 / min(s["zeta"] for s in a["shells"].values()))) for a in m["atoms"]]
    width = R + pads[0] + pads[1]
    z, x = np.meshgrid(np.linspace(-pads[0], R + pads[1], 220), np.linspace(-0.27 * width, 0.27 * width, 120))
    for row, label in enumerate(shown):
        o = [mo for mo in m["mos"] if mo["label"] == label][0]
        axm = fig.add_axes([0.63, 0.545 - 0.50 * row, 0.36, 0.36])
        psi = 0 * z
        for (at, sh), c in zip(m["basis"][o["type"]], o["c"]):
            s = m["atoms"][at]["shells"][sh]
            dz = z - at * R
            r = np.sqrt(x**2 + dz**2) + 1e-9
            psi = psi + c * radial(s["n"], s["zeta"], r) * (0.28209479 if sh == "s" else 0.48860251 * (x if o["type"] == "p" else dz) / r)
        if o["kind"] == "b" and o["type"] == "s" and psi[60, int(np.argmin(np.abs(z[0] - R / 2)))] < 0:
            psi = -psi                                    # a bonding orbital is drawn positive between the nuclei
        v = np.clip(psi / (0.55 * np.abs(psi).max()), -1, 1)
        axm.contourf(z, x, v, levels=np.linspace(-1, 1, 14), cmap=lobes)
        axm.plot([0, R], [0, 0], "o", color="k", ms=3.5)
        for at, zc in enumerate((0, R)):
            axm.text(zc, -0.235 * width, m["atoms"][at]["symbol"], ha="center", va="center", fontsize=12.5)
        axm.set_title(tex(label) + {"b": "  bonding", "a": "  antibonding", "n": "  nonbonding"}[o["kind"]], fontsize=13, color=colour[o["kind"]], pad=3, loc="left")
        axm.set_aspect("equal"); axm.set_xticks([]); axm.set_yticks([])
        for side in axm.spines.values():
            side.set_color("#ced4da")
    fig.savefig(f"{OUT}/hf_mo.png", dpi=200)
    print("wrote", f"{OUT}/hf_mo.png")
    return fig, None


# ------------------------------------------------------------ carbon monoxide: the atomic levels of C and O, the molecular orbitals with their electrons, and its highest filled and lowest empty orbital drawn out (still; extended Huckel data)
@register
def co_mo():
    import os, json
    from math import factorial
    from matplotlib.colors import LinearSegmentedColormap
    key, shown = "CO", ("σ_{2p}", "π*_{2p}")                       # the molecule, and the two orbitals drawn at the right
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    m = {mol["key"]: mol for mol in json.load(open(f"{DATA}/diatomics.json"))}[key]
    tex = lambda s: "$" + s.replace("σ", r"\sigma").replace("π", r"\pi").replace("*", "^*") + "$" if s[0] in "σπ" else s
    radial = lambda n, zeta, r: (2 * zeta)**(n + 0.5) / np.sqrt(factorial(2 * n)) * r**(n - 1) * np.exp(-zeta * r)
    lobes = LinearSegmentedColormap.from_list("lobes", [ORANGE, "white", TEAL])
    colour = {"b": TEAL, "a": ORANGE, "n": GRAY}
    # heights keep the order of the levels, not their spacing: every gap is drawn between 0.62 and 1
    energies = sorted([s["E"] for a in m["atoms"] for s in a["shells"].values()] + [o["E"] for o in m["mos"]])
    levels = [energies[0]]
    for e in energies:
        if e - levels[-1] > 0.03:
            levels.append(e)
    pos = [0.0]
    for lo, hi in zip(levels, levels[1:]):
        pos.append(pos[-1] + min(1.0, max(0.62, 0.15 * (hi - lo))))
    yof = lambda E: pos[int(np.argmin([abs(E - l) for l in levels]))]
    fig = plt.figure(figsize=(8.2, 4.3))
    ax = fig.add_axes([0.0, 0.01, 0.60, 0.98]); ax.axis("off")
    XA, XM, XB, top = 0.0, 3.1, 6.2, pos[-1] + 0.75
    edge = [{}, {}]
    for at, atom in enumerate(m["atoms"]):                # the atomic levels at the sides
        xc, d = (XA, XB)[at], (-1, 1)[at]
        ax.text(xc, top, atom["symbol"], ha="center", va="center", fontsize=17, fontweight="bold")
        for sh, s in atom["shells"].items():
            y, half = yof(s["E"]), (0.72 if sh == "p" else 0.36)
            for off in ((-0.5, 0, 0.5) if sh == "p" else (0,)):
                ax.hlines(y, xc + off - (0.19 if sh == "p" else 0.36), xc + off + (0.19 if sh == "p" else 0.36), color="#adb5bd", lw=4.5)
            edge[at][sh] = (xc - d * (half + 0.08), y)
            ax.text(xc + d * (half + 0.16), y + 0.03, f"{s['n']}{sh}", ha="left" if at else "right", va="bottom", fontsize=13.5)
            ax.text(xc + d * (half + 0.16), y - 0.06, f"{s['E']:.1f} eV".replace("-", "−"), ha="left" if at else "right", va="top", fontsize=10.5, color=GRAY)
    ax.text(XM, top, "".join(f"$_{c}$" if c.isdigit() else c for c in key), ha="center", va="center", fontsize=17, fontweight="bold")
    left, ys = m["electrons"], [yof(o["E"]) for o in m["mos"]]
    for i, o in enumerate(m["mos"]):                      # the molecular orbitals, filled from the bottom
        y, col, pi = ys[i], colour[o["kind"]], o["type"] == "p"
        n_here = min(left, 4 if pi else 2); left -= n_here
        centers, w = ((XM - 0.74, XM + 0.74), 0.36) if pi else ((XM,), 0.46)
        for (at, sh), g in zip(m["basis"][o["type"]], o["gross"]):   # a darker line for a larger share
            if g > 0.07:
                x1 = centers[0] - w - 0.08 if at == 0 else (centers[-1] + w + 0.08 if pi else XM + 1.45)
                ax.plot([edge[at][sh][0], x1], [edge[at][sh][1], y], color="#495057", lw=1, ls=(0, (4, 3)), alpha=0.2 + 0.8 * min(1, g), zorder=0)
        for b, xc in enumerate(centers):
            ax.hlines(y, xc - w, xc + w, color=col, lw=4.5)
            n = (1 if n_here > b else 0) + (1 if n_here > len(centers) + b else 0)
            for k in range(n):
                xe, up = xc + (0.13 if n == 2 else 0) * (2 * k - 1), k == 0
                ax.annotate("", xy=(xe, y + (0.25 if up else -0.25)), xytext=(xe, y - (0.25 if up else -0.25)),
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4, mutation_scale=11, shrinkA=0, shrinkB=0))
        twin = any(j != i and other["type"] != o["type"] and abs(ys[j] - y) < 0.3 for j, other in enumerate(m["mos"]))
        lx, ha = ((XM - 1.25, "right") if not pi else (XM + 1.25, "left")) if twin else ((XM, "center") if pi else (XM + 0.56, "left"))
        if pi and not twin and o["label"][0] not in "σπ":     # a p orbital kept by one atom: its name goes on the other side
            lx, ha = (XM - 1.2, "right") if o["shareB"] > 0.5 else (XM + 1.2, "left")
        ax.text(lx, y + (0.2 if twin else 0), tex(o["label"]), ha=ha, va="center", fontsize=13.5, color=col,
                bbox=dict(fc="white", ec="none", pad=0.6))
    ax.set_xlim(-2.5, 8.4); ax.set_ylim(-0.55, top + 0.4)
    # two of the orbitals on a plane through the nuclei
    R = m["R"] / 0.529177
    pads = [max(3.8, min(7.0, 7.5 / min(s["zeta"] for s in a["shells"].values()))) for a in m["atoms"]]
    width = R + pads[0] + pads[1]
    z, x = np.meshgrid(np.linspace(-pads[0], R + pads[1], 220), np.linspace(-0.27 * width, 0.27 * width, 120))
    for row, label in enumerate(shown):
        o = [mo for mo in m["mos"] if mo["label"] == label][0]
        axm = fig.add_axes([0.63, 0.545 - 0.50 * row, 0.36, 0.36])
        psi = 0 * z
        for (at, sh), c in zip(m["basis"][o["type"]], o["c"]):
            s = m["atoms"][at]["shells"][sh]
            dz = z - at * R
            r = np.sqrt(x**2 + dz**2) + 1e-9
            psi = psi + c * radial(s["n"], s["zeta"], r) * (0.28209479 if sh == "s" else 0.48860251 * (x if o["type"] == "p" else dz) / r)
        if o["kind"] == "b" and o["type"] == "s" and psi[60, int(np.argmin(np.abs(z[0] - R / 2)))] < 0:
            psi = -psi                                    # a bonding orbital is drawn positive between the nuclei
        v = np.clip(psi / (0.55 * np.abs(psi).max()), -1, 1)
        axm.contourf(z, x, v, levels=np.linspace(-1, 1, 14), cmap=lobes)
        axm.plot([0, R], [0, 0], "o", color="k", ms=3.5)
        for at, zc in enumerate((0, R)):
            axm.text(zc, -0.235 * width, m["atoms"][at]["symbol"], ha="center", va="center", fontsize=12.5)
        axm.set_title(tex(label) + {"b": "  bonding", "a": "  antibonding", "n": "  nonbonding"}[o["kind"]], fontsize=13, color=colour[o["kind"]], pad=3, loc="left")
        axm.set_aspect("equal"); axm.set_xticks([]); axm.set_yticks([])
        for side in axm.spines.values():
            side.set_color("#ced4da")
    fig.savefig(f"{OUT}/co_mo.png", dpi=200)
    print("wrote", f"{OUT}/co_mo.png")
    return fig, None


# ------------------------------------------------------------ Huckel orbitals of butadiene: levels in units of beta and the four orbitals as circles on the carbons (still)
@register
def huckel_butadiene():
    from matplotlib.patches import Circle
    H = np.diag(np.ones(3), 1) + np.diag(np.ones(3), -1)            # 1 between bonded carbons: energies are alpha + x beta
    xval, vec = np.linalg.eigh(-H)                                  # beta is negative: the largest x is the lowest level
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    for k in range(4):
        x, c = -xval[k], vec[:, k] * np.sign(vec[0, k])
        y = 1.15 * k
        col = TEAL if x > 0 else ORANGE
        ax.hlines(y, 0, 1.3, color=col, lw=3.2)
        ax.text(-0.15, y, rf"$\alpha {'+' if x > 0 else '-'} {abs(x):.3f}\,\beta$", ha="right", va="center", fontsize=13.5, color=col)
        if k < 2:
            for dx, up in ((-0.16, True), (0.16, False)):
                ax.annotate("", xy=(0.65 + dx, y + (0.3 if up else -0.3)), xytext=(0.65 + dx, y - (0.3 if up else -0.3)),
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5, mutation_scale=12, shrinkA=0, shrinkB=0))
        for i in range(4):                                          # the orbital: a circle on each carbon, area = weight, colour = sign
            xc = 2.6 + 0.95 * i
            ax.add_patch(Circle((xc, y), 0.62 * abs(c[i]), fc=TEAL if c[i] > 0 else ORANGE, ec="none", alpha=0.75))
            ax.plot(xc, y, "o", color="k", ms=3)
        ax.plot([2.6, 2.6 + 0.95 * 3], [y, y], color="k", lw=0.8, zorder=0)
        nodes = k
        ax.text(6.05, y, f"{nodes} node" + ("" if nodes == 1 else "s"), ha="left", va="center", fontsize=12.5, color=GRAY)
    ax.set_xlim(-2.3, 7.4); ax.set_ylim(-0.7, 4.15); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/huckel_butadiene.png", dpi=200)
    print("wrote", f"{OUT}/huckel_butadiene.png")
    return fig, None


# ------------------------------------------------------------ Huckel orbitals of benzene: the level pattern and the six orbitals on the ring (still)
@register
def huckel_benzene():
    from matplotlib.patches import Circle
    s3 = np.sqrt(3)
    orbs = [(2.0, [1, 1, 1, 1, 1, 1], 0.0), (1.0, [2, 1, -1, -2, -1, 1], -0.75), (1.0, [0, 1, 1, 0, -1, -1], 0.75),
            (-1.0, [2, -1, -1, 2, -1, -1], -0.75), (-1.0, [0, 1, -1, 0, 1, -1], 0.75), (-2.0, [1, -1, 1, -1, 1, -1], 0.0)]
    ang = np.pi / 2 - np.arange(6) * np.pi / 3
    fig, ax = plt.subplots(figsize=(7.0, 4.3))
    ylev = {2.0: 0.0, 1.0: 1.45, -1.0: 3.2, -2.0: 4.65}
    for x, c, dx in orbs:
        c = np.array(c, float); c /= np.linalg.norm(c)
        y = ylev[x]; col = TEAL if x > 0 else ORANGE
        xl = 0.75 + 1.05 * dx
        ax.hlines(y, xl - 0.42, xl + 0.42, color=col, lw=3.2)
        if x > 0:
            for d, up in ((-0.13, True), (0.13, False)):
                ax.annotate("", xy=(xl + d, y + (0.3 if up else -0.3)), xytext=(xl + d, y - (0.3 if up else -0.3)),
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5, mutation_scale=12, shrinkA=0, shrinkB=0))
        xc = 5.2 + 2.2 * dx
        ring = np.array([xc + 0.5 * np.cos(ang), y + 0.5 * np.sin(ang)])
        ax.plot(np.append(ring[0], ring[0, 0]), np.append(ring[1], ring[1, 0]), color="k", lw=0.8, zorder=0)
        for i in range(6):
            if abs(c[i]) > 1e-9:
                ax.add_patch(Circle((ring[0, i], ring[1, i]), 0.42 * abs(c[i]), fc=TEAL if c[i] > 0 else ORANGE, ec="none", alpha=0.75))
            ax.plot(ring[0, i], ring[1, i], "o", color="k", ms=2.5)
    for x, y in ylev.items():
        ax.text(-0.95, y, rf"$\alpha {'+' if x > 0 else '-'} {'2' if abs(x) == 2 else ''}\beta$", ha="right", va="center", fontsize=13.5,
                color=TEAL if x > 0 else ORANGE)
    ax.set_xlim(-2.6, 8.2); ax.set_ylim(-0.8, 5.5); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(f"{OUT}/huckel_benzene.png", dpi=200)
    print("wrote", f"{OUT}/huckel_benzene.png")
    return fig, None


# ------------------------------------------------------------ ferrocene: the molecule, every valence level, the frontier levels enlarged and coloured by what they are made of, and three of the orbitals (still; extended Huckel data from scripts/make_ch07_ferrocene.py)
@register
def ferrocene_mo():
    import os, json
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Circle, Rectangle, Polygon
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    F = json.load(open(f"{DATA}/ferrocene.json"))
    lobes = LinearSegmentedColormap.from_list("lobes", [ORANGE, "white", TEAL])
    fig = plt.figure(figsize=(10.6, 4.6))
    # the molecule: two five-membered rings with the iron atom between them
    ax = fig.add_axes([0.0, 0.08, 0.125, 0.84]); ax.axis("off"); ax.set_aspect("equal")
    ang = 0.35 + 2 * np.pi * np.arange(6) / 5
    for zc in (-1.3, 1.3):
        ax.plot([0, 0], [0, zc], color=GRAY, lw=1, ls=":", zorder=0)
        ax.plot(np.cos(ang), zc + 0.33 * np.sin(ang), color="k", lw=2, zorder=2)
        for a in ang[:5]:
            ax.plot([np.cos(a), 1.4 * np.cos(a)], [zc + 0.33 * np.sin(a), zc + 0.33 * 1.4 * np.sin(a)], color=GRAY, lw=1.3, zorder=1)
            ax.plot(np.cos(a), zc + 0.33 * np.sin(a), "o", color="k", ms=4, zorder=3)
    ax.add_patch(Circle((0, 0), 0.32, fc=ORANGE, ec="none", zorder=4))
    ax.text(0, 0, "Fe", ha="center", va="center", fontsize=12, color="white", fontweight="bold", zorder=5)
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-2.0, 2.0)
    # every valence level up to -5 eV
    lo, hi = -15.3, -8.2                                  # the window that is enlarged
    axa = fig.add_axes([0.19, 0.10, 0.06, 0.86])
    for l in F["levels"]:
        if -31 < l["E"] < -5:
            axa.hlines(l["E"], 0, 1, color="#495057", lw=0.9)
    axa.add_patch(Rectangle((-0.12, lo), 1.24, hi - lo, fc="none", ec=CARDINAL, lw=1.2, clip_on=False))
    axa.set_xlim(-0.2, 1.2); axa.set_ylim(-31, -5); axa.set_xticks([])
    axa.set_ylabel("energy (eV)", fontsize=13.5); axa.tick_params(labelsize=12)
    for side in ("top", "right", "bottom"):
        axa.spines[side].set_visible(False)
    # the window enlarged: orange for iron d, teal for the ring pi orbitals, gray for the rest; two bars for a pair
    axz = fig.add_axes([0.305, 0.10, 0.14, 0.86])
    lev = [l for l in F["levels"] if lo < l["E"] < hi]
    first = [i for i, l in enumerate(F["levels"]) if lo < l["E"] < hi][0]
    marks = {F["maps"][k]["index"]: n for n, k in zip("abc", ("bonding", "iron", "antibonding"))}
    i = 0
    while i < len(lev):
        pair = i + 1 < len(lev) and abs(lev[i + 1]["E"] - lev[i]["E"]) < 0.02
        l = lev[i]
        rich = l["d"] + l["pi"] > 0.5
        for x0 in ((0.0, 0.56) if pair else (0.0,)):
            for share, col in ((l["d"], ORANGE), (l["pi"], TEAL), (1 - l["d"] - l["pi"], "#ced4da")):
                if rich:
                    axz.hlines(l["E"], x0, x0 + 0.46 * share, color=col, lw=5)
                    x0 += 0.46 * share
            if not rich:
                axz.hlines(l["E"], x0, x0 + 0.46, color="#adb5bd", lw=1.3)
        for k in ((i, i + 1) if pair else (i,)):
            if first + k in marks:
                axz.text(1.1, l["E"], marks[first + k], ha="left", va="center", fontsize=14.5, fontweight="bold")
        i += 2 if pair else 1
    homo, lumo = F["levels"][F["pairs"] - 1]["E"], F["levels"][F["pairs"]]["E"]
    axz.axhline((homo + lumo) / 2, color=CARDINAL, lw=1, ls=(0, (5, 4)))
    axz.text(1.3, (homo + lumo) / 2 + 0.1, "empty", ha="right", va="bottom", fontsize=12.5, color=CARDINAL)
    axz.text(1.3, (homo + lumo) / 2 - 0.1, "filled", ha="right", va="top", fontsize=12.5, color=CARDINAL)
    axz.set_xlim(-0.08, 1.32); axz.set_ylim(lo, hi); axz.set_xticks([]); axz.tick_params(labelsize=12)
    for side in ("top", "right", "bottom"):
        axz.spines[side].set_visible(False)
    yf = lambda E: 0.10 + 0.86 * (E + 31) / 26            # the window opens into the enlarged panel
    fig.add_artist(Polygon([(0.2465, yf(lo)), (0.2465, yf(hi)), (0.305, 0.96), (0.305, 0.10)], closed=True,
                           transform=fig.transFigure, fc=CARDINAL, ec="none", alpha=0.08))
    # three orbitals on a plane through the axis; the rings are seen edge on
    x, z = np.array(F["x"]), np.array(F["z"])
    rc, zr = 1.2249 / 0.529177, 1.66 / 0.529177
    titles = {"bonding": "a   ring $\\pi$ with $d_{xz}$", "iron": "b   $d_{z^2}$", "antibonding": "c   antibonding"}
    for j, name in enumerate(("bonding", "iron", "antibonding")):
        axm = fig.add_axes([0.468 + 0.178 * j, 0.10, 0.172, 0.80])
        v = np.array(F["maps"][name]["values"])
        v = np.clip(v / (0.2 * np.abs(v).max()), -1, 1)
        axm.contourf(x, z, v, levels=np.linspace(-1, 1, 14), cmap=lobes)
        for zc in (-zr, zr):
            axm.plot([-rc * np.cos(np.pi / 5), rc], [zc, zc], color="k", lw=1.6)
        axm.plot(0, 0, "o", color="k", ms=4)
        axm.set_title(titles[name], fontsize=13.5, loc="left", pad=4)
        axm.set_xlabel(f"{F['maps'][name]['E']:.1f} eV".replace("-", "−"), fontsize=12.5, color=GRAY, labelpad=4)
        axm.set_xlim(-4.7, 4.7); axm.set_ylim(-6.1, 6.1)
        axm.set_aspect("equal"); axm.set_xticks([]); axm.set_yticks([])
        for side in axm.spines.values():
            side.set_color("#ced4da")
    fig.savefig(f"{OUT}/ferrocene_mo.png", dpi=200)
    print("wrote", f"{OUT}/ferrocene_mo.png")
    return fig, None


# ============================================================ lecture 7.3, merged 2026-12-09: Gaussians, conjugated molecules, a reaction
# Conjugated molecules come from Hartree-Fock in the 6-31G basis (scripts/make_ch07_pi_data.py writes
# ch07/data/pi_orbitals.json); positive lobes TEAL, negative ORANGE, filled levels TEAL, empty ORANGE.
# The reaction H + H2 runs on the London-Eyring-Polanyi-Sato surface of demo 19 (Sato constant 0.13: saddle at
# r1 = r2 = 1.762 a0, 0.442 eV above H + H2), atoms on a line; a collision that turns back PURPLE, one that reacts ORANGE.

# ------------------------------------------------------------ atomic orbitals for the idea, Gaussians for the numbers: a 1s orbital from three Gaussians, and the bonding orbital of H2 from Hartree-Fock (still)
@register
def gaussian_orbital():
    from pyscf import gto, scf
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.2, 4.0), gridspec_kw={"wspace": 0.2})
    # left: a hydrogen 1s orbital and the three Gaussians of the STO-3G basis that stand in for it
    r = np.linspace(0, 4.5, 451)
    expo, coef = np.array([2.227660584, 0.405771156, 0.109818]), np.array([0.15432897, 0.53532814, 0.44463454])
    parts = [c * (2 * a / np.pi)**0.75 * np.exp(-a * r**2) for a, c in zip(expo, coef)]
    for g in parts:
        ax.plot(r, g, color=GRAY, lw=1.3, ls=(0, (5, 3)))
    ax.plot(r, np.exp(-r) / np.sqrt(np.pi), color="k", lw=2.4)
    ax.plot(r, sum(parts), color=TEAL, lw=2.4)
    ax.text(0.14, 0.53, "1s orbital, $e^{-r}$", fontsize=13, ha="left", va="center")
    ax.text(0.62, 0.36, "sum of three Gaussians", fontsize=13, color=TEAL, ha="left", va="center")
    ax.text(2.2, 0.135, "each Gaussian, $e^{-a r^2}$", fontsize=13, color=GRAY, ha="left", va="center")
    ax.set_xlim(0, 4.5); ax.set_ylim(0, 0.6); ax.set_yticks([]); ax.tick_params(labelsize=12)
    ax.set_xlabel("distance from the nucleus $r$ ($a_0$)", fontsize=13); ax.set_ylabel(r"$\psi$", fontsize=14)
    # right: the bonding orbital of H2 along the bond, from two 1s orbitals and from Hartree-Fock with many Gaussians
    R = 1.4
    z = np.linspace(-3.6, 3.6, 721)
    S = np.exp(-R) * (1 + R + R**2 / 3)
    lcao = (np.exp(-np.abs(z + R / 2)) + np.exp(-np.abs(z - R / 2))) / np.sqrt(np.pi) / np.sqrt(2 * (1 + S))
    mol = gto.M(atom=f"H 0 0 {-R / 2}; H 0 0 {R / 2}", unit="bohr", basis="cc-pvtz", verbose=0)
    mf = scf.RHF(mol).run()
    sigma = mol.eval_gto("GTOval", np.column_stack([0 * z, 0 * z, z])) @ mf.mo_coeff[:, 0]
    sigma *= np.sign(sigma[len(z) // 2])
    bx.plot(z, lcao, color=GRAY, lw=2.0, ls=(0, (5, 3)))
    bx.plot(z, sigma, color=TEAL, lw=2.6)
    for zz in (-R / 2, R / 2):
        bx.plot(zz, 0, "o", color="k", ms=5, clip_on=False)
    bx.text(-3.5, 0.30, "$1s_A + 1s_B$", fontsize=13, color=GRAY, ha="left", va="center")
    bx.text(-3.5, 0.42, f"Hartree-Fock,\n{mol.npgto_nr()} Gaussians", fontsize=13, color=TEAL, ha="left", va="center", linespacing=1.15)
    bx.set_xlim(-3.6, 3.6); bx.set_ylim(0, 1.06 * sigma.max()); bx.set_yticks([]); bx.tick_params(labelsize=13)
    bx.set_xticks([-R / 2, R / 2]); bx.set_xticklabels(["A", "B"])
    bx.set_ylabel(r"$\sigma$ of H$_2$", fontsize=14)
    fig.subplots_adjust(left=0.05, right=0.985, top=0.97, bottom=0.15)
    fig.savefig(f"{OUT}/gaussian_orbital.png", dpi=200)
    print("wrote", f"{OUT}/gaussian_orbital.png")
    return fig, None


# ------------------------------------------------------------ the four pi orbitals of butadiene from Hartree-Fock: levels in eV and each orbital seen from above (still)
@register
def pi_butadiene():
    import os, json
    from matplotlib.colors import LinearSegmentedColormap
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    M = json.load(open(f"{DATA}/pi_orbitals.json"))["butadiene"]
    lobes = LinearSegmentedColormap.from_list("lobes", [ORANGE, "white", TEAL])
    C, gx, gy = np.array(M["carbons"]), np.array(M["gx"]), np.array(M["gy"])
    fig = plt.figure(figsize=(7.6, 5.0))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    for k, lev in enumerate(M["levels"]):
        y0 = 0.035 + 0.243 * k
        yc = y0 + 0.105
        col = TEAL if lev["filled"] else ORANGE
        ax.hlines(yc, 0.27, 0.43, color=col, lw=3.4)
        ax.text(0.245, yc, f"{lev['E']:+.1f} eV".replace("-", "−"), ha="right", va="center", fontsize=14, color=col)
        if lev["filled"]:
            for dx, up in ((-0.02, True), (0.02, False)):
                ax.annotate("", xy=(0.35 + dx, yc + (0.055 if up else -0.055)), xytext=(0.35 + dx, yc - (0.055 if up else -0.055)),
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=1.6, mutation_scale=13, shrinkA=0, shrinkB=0))
        am = fig.add_axes([0.50, y0, 0.33, 0.21])
        v = np.array(lev["map"])
        am.contourf(gx, gy, np.clip(v / np.abs(v).max(), -1, 1), levels=np.linspace(-1, 1, 14), cmap=lobes)
        am.plot(C[:, 0], C[:, 1], "-o", color="k", lw=1.5, ms=4)
        am.set_aspect("equal"); am.axis("off")
        ax.text(0.855, yc, f"{k} node" + ("" if k == 1 else "s"), ha="left", va="center", fontsize=13.5, color=GRAY)
    fig.savefig(f"{OUT}/pi_butadiene.png", dpi=200)
    print("wrote", f"{OUT}/pi_butadiene.png")
    return fig, None


# ------------------------------------------------------------ the six pi orbitals of benzene from Hartree-Fock: levels in eV, degenerate pairs side by side (still)
@register
def pi_benzene():
    import os, json
    from matplotlib.colors import LinearSegmentedColormap
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    M = json.load(open(f"{DATA}/pi_orbitals.json"))["benzene"]
    lobes = LinearSegmentedColormap.from_list("lobes", [ORANGE, "white", TEAL])
    C, gx, gy = np.array(M["carbons"]), np.array(M["gx"]), np.array(M["gy"])
    ring = np.vstack([C, C[:1]])
    fig = plt.figure(figsize=(7.2, 5.6))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    rows = [(0, (0,)), (1, (1, 2)), (2, (3, 4)), (3, (5,))]         # row, the orbitals drawn in it
    w, h = 0.168, 0.216                                             # a square map, in figure fractions
    for row, ks in rows:
        y0 = 0.025 + 0.245 * row
        yc = y0 + h / 2
        lev = M["levels"][ks[0]]
        col = TEAL if lev["filled"] else ORANGE
        ax.text(0.20, yc, f"{lev['E']:+.1f} eV".replace("-", "−"), ha="right", va="center", fontsize=14, color=col)
        for n, k in enumerate(ks):
            off = (n - (len(ks) - 1) / 2)
            xl = 0.33 + 0.115 * off
            ax.hlines(yc, xl - 0.045, xl + 0.045, color=col, lw=3.4)
            if lev["filled"]:
                for dx, up in ((-0.014, True), (0.014, False)):
                    ax.annotate("", xy=(xl + dx, yc + (0.05 if up else -0.05)), xytext=(xl + dx, yc - (0.05 if up else -0.05)),
                                arrowprops=dict(arrowstyle="-|>", color="k", lw=1.6, mutation_scale=13, shrinkA=0, shrinkB=0))
            am = fig.add_axes([0.70 + 0.19 * off - w / 2, y0, w, h])
            v = np.array(M["levels"][k]["map"])
            am.contourf(gx, gy, np.clip(v / np.abs(v).max(), -1, 1), levels=np.linspace(-1, 1, 14), cmap=lobes)
            am.plot(ring[:, 0], ring[:, 1], "-o", color="k", lw=1.5, ms=3.5)
            am.set_aspect("equal"); am.axis("off")
    fig.savefig(f"{OUT}/pi_benzene.png", dpi=200)
    print("wrote", f"{OUT}/pi_benzene.png")
    return fig, None


# ------------------------------------------------------------ Huckel's two-number model against Hartree-Fock: every pi orbital energy of four molecules against its Huckel level (still)
@register
def huckel_trend():
    import os, json
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    DATA = "data" if os.path.isdir("data") else "ch07/data"
    M = json.load(open(f"{DATA}/pi_orbitals.json"))
    marks = {"ethylene": "o", "butadiene": "s", "hexatriene": "^", "benzene": "D"}
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    for filled, col in ((True, TEAL), (False, ORANGE)):
        x = np.array([l["x"] for m in M.values() for l in m["levels"] if l["filled"] == filled])
        E = np.array([l["E"] for m in M.values() for l in m["levels"] if l["filled"] == filled])
        slope, intercept = np.polyfit(x, E, 1)
        xs = np.array([x.min() - 0.15, x.max() + 0.15])
        ax.plot(xs, intercept + slope * xs, color=col, lw=1.6, ls=(0, (5, 3)), zorder=1)
        for name, mk in marks.items():
            pts = [(l["x"], l["E"]) for l in M[name]["levels"] if l["filled"] == filled]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], mk, color=col, ms=8.5, mec="white", mew=0.8, zorder=3,
                    label=name if filled else None)
    ax.text(1.25, -6.6, "filled", fontsize=13.5, color=TEAL, ha="center")
    ax.text(-1.25, 9.6, "empty", fontsize=13.5, color=ORANGE, ha="center")
    leg = ax.legend(fontsize=12.5, frameon=False, loc="upper left", handletextpad=0.3, borderaxespad=0.2)
    for hd in leg.legend_handles:
        hd.set_color(GRAY)
    ax.set_xlim(2.3, -2.3); ax.set_ylim(-15.5, 12)
    ax.set_xticks([2, 1, 0, -1, -2])
    ax.set_xticklabels([r"$\alpha + 2\beta$", r"$\alpha + \beta$", r"$\alpha$", r"$\alpha - \beta$", r"$\alpha - 2\beta$"])
    ax.tick_params(labelsize=12.5)
    ax.set_xlabel("level in Hückel's model", fontsize=13.5); ax.set_ylabel("Hartree-Fock orbital energy (eV)", fontsize=13.5)
    fig.subplots_adjust(left=0.12, right=0.98, top=0.97, bottom=0.14)
    fig.savefig(f"{OUT}/huckel_trend.png", dpi=200)
    print("wrote", f"{OUT}/huckel_trend.png")
    return fig, None


# ------------------------------------------------------------ H + H2 on a line: the potential energy surface with its valley floor and saddle, and the energy along the floor (still)
@register
def h3_surface():
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    EV, A0 = 27.2114, 0.529177
    D, re, be, kS = 4.747 / EV, 0.7414 / A0, 1.942 * A0, 0.13       # Morse curve of H2 (hartree, bohr) and Sato's constant
    bound = lambda r: D * (np.exp(-2 * be * (r - re)) - 2 * np.exp(-be * (r - re)))
    unbound = lambda r: D / 2 * (np.exp(-2 * be * (r - re)) + 2 * np.exp(-be * (r - re)))
    Q = lambda r: (bound(r) + (1 - kS) / (1 + kS) * unbound(r)) / 2  # Coulomb and exchange parts of one pair
    X = lambda r: (bound(r) - (1 - kS) / (1 + kS) * unbound(r)) / 2
    V = lambda r1, r2: (Q(r1) + Q(r2) + Q(r1 + r2) - np.sqrt(((X(r1) - X(r2))**2 + (X(r2) - X(r1 + r2))**2
                                                              + (X(r1 + r2) - X(r1))**2) / 2) + D) * EV   # London's formula; eV above H + H2
    r = np.linspace(0.85, 5.2, 300)
    R1, R2 = np.meshgrid(r, r)
    diff = np.linspace(-3.4, 3.4, 273)                              # the valley floor: for each r1 - r2 the lowest point
    tot = np.linspace(2.0, 5.0, 601)[:, None] + np.abs(diff)[None, :]
    f1, f2 = (tot + diff) / 2, (tot - diff) / 2
    best = np.argmin(V(f1, f2), axis=0)
    f1, f2 = f1[best, np.arange(len(diff))], f2[best, np.arange(len(diff))]
    prof = V(f1, f2)
    mid = len(diff) // 2
    fig = plt.figure(figsize=(9.4, 4.4))
    ax = fig.add_axes([0.065, 0.14, 0.40, 0.83])
    ax.contourf(R1, R2, np.minimum(V(R1, R2), 3.0), levels=np.linspace(-0.01, 3.0, 13), cmap="Greys", alpha=0.55)
    ax.contour(R1, R2, V(R1, R2), levels=np.arange(0.25, 3.01, 0.25), colors=GRAY, linewidths=0.6)
    ax.plot(f1, f2, color=TEAL, lw=2.6)
    for tip, tail in ((-50, -36), (36, 50)):                         # the direction of the reaction: in along r1, out along r2
        ax.annotate("", xy=(f1[tip], f2[tip]), xytext=(f1[tail], f2[tail]), arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2.6, mutation_scale=20))
    ax.plot(f1[mid], f2[mid], "X", color=CARDINAL, ms=12, mec="white", mew=1, zorder=5)
    ax.text(4.4, 1.75, "H + H$_2$", fontsize=13.5, ha="center", va="bottom")
    ax.text(1.95, 4.75, "H$_2$ + H", fontsize=13.5, ha="left", va="center")
    ax.text(f1[mid] + 0.2, f2[mid] + 0.2, "saddle", fontsize=13.5, color=CARDINAL, ha="left", va="bottom")
    ax.set_xlim(0.85, 5.2); ax.set_ylim(0.85, 5.2); ax.set_aspect("equal"); ax.tick_params(labelsize=12)
    ax.set_xlabel("$r_1$: A to B ($a_0$)", fontsize=13.5); ax.set_ylabel("$r_2$: B to C ($a_0$)", fontsize=13.5)
    bx = fig.add_axes([0.575, 0.14, 0.41, 0.60])
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(f1), np.diff(f2)))]); s -= s[mid]   # distance along the floor
    bx.plot(-s, prof, color=TEAL, lw=2.8)
    bx.plot(0, prof[mid], "X", color=CARDINAL, ms=12, mec="white", mew=1, zorder=5, clip_on=False)
    bx.annotate("", xy=(1.5, prof[mid]), xytext=(1.5, 0), arrowprops=dict(arrowstyle="<|-|>", color=CARDINAL, lw=1.5, mutation_scale=13, shrinkA=0, shrinkB=0))
    bx.hlines(prof[mid], 0, 1.7, color=CARDINAL, lw=0.8, ls=":")
    bx.text(1.62, prof[mid] / 2, f"{prof[mid]:.2f} eV", fontsize=13.5, color=CARDINAL, ha="left", va="center")
    bx.set_xlim(-3.3, 3.3); bx.set_ylim(-0.03, 0.56); bx.set_xticks([]); bx.tick_params(labelsize=12)
    bx.set_xlabel("along the valley floor", fontsize=13.5); bx.set_ylabel("energy (eV)", fontsize=13.5)
    cx = fig.add_axes([0.575, 0.76, 0.41, 0.21]); cx.axis("off"); cx.set_xlim(-3.3, 3.3); cx.set_ylim(-1, 1); cx.set_aspect("equal")
    for x0, gaps in ((-2.25, (1.05, 0.42)), (0.0, (0.55, 0.55)), (2.25, (0.42, 1.05))):   # reactants, saddle, products
        xs = np.array([-gaps[0], 0, gaps[1]]) + x0 + (gaps[0] - gaps[1]) / 2
        for xa, xb, g in ((xs[0], xs[1], gaps[0]), (xs[1], xs[2], gaps[1])):
            if g < 0.6:
                cx.plot([xa, xb], [0, 0], color="k", lw=2.4 if g < 0.5 else 1.4, ls="-" if g < 0.5 else (0, (2, 1.5)), zorder=1)
        for xa, lab, col in zip(xs, "ABC", ("#343a40", TEAL, TEAL)):
            cx.plot(xa, 0, "o", color=col, ms=17, zorder=2)
            cx.text(xa, 0, lab, color="white", fontsize=10.5, fontweight="bold", ha="center", va="center", zorder=3)
    fig.savefig(f"{OUT}/h3_surface.png", dpi=200)
    print("wrote", f"{OUT}/h3_surface.png")
    return fig, None


# ------------------------------------------------------------ H + H2, two collisions on the same surface: at 0.20 eV the atom turns back, at 0.50 eV it takes a partner (animation)
@register
def h3_reaction():
    EV, A0, FS = 27.2114, 0.529177, 0.0241888
    D, re, be, kS = 4.747 / EV, 0.7414 / A0, 1.942 * A0, 0.13
    bound = lambda r: D * (np.exp(-2 * be * (r - re)) - 2 * np.exp(-be * (r - re)))
    unbound = lambda r: D / 2 * (np.exp(-2 * be * (r - re)) + 2 * np.exp(-be * (r - re)))
    Q = lambda r: (bound(r) + (1 - kS) / (1 + kS) * unbound(r)) / 2
    X = lambda r: (bound(r) - (1 - kS) / (1 + kS) * unbound(r)) / 2
    V = lambda r1, r2: (Q(r1) + Q(r2) + Q(r1 + r2) - np.sqrt(((X(r1) - X(r2))**2 + (X(r2) - X(r1 + r2))**2
                                                              + (X(r1 + r2) - X(r1))**2) / 2))            # hartree
    m = 1.00783 * 1822.888                                          # mass of H in electron masses
    w, wx = be * np.sqrt(4 * D / m), be**2 / m                      # Morse vibration of H2 (reduced mass m/2)
    E_vib = w / 2 - wx / 4                                          # zero-point energy
    dt, nsteps, hh = 4.0, 620, 1e-4
    paths = {}
    for E_coll in (0.20, 0.50):                                     # collision energy in eV
        v_rel, u = np.sqrt(3 * E_coll / EV / m), np.sqrt(4 * E_vib / m)
        x = np.array([-6.0, 0.0, re])                               # A far to the left, BC at its bond length
        v = np.array([2 * v_rel / 3, -v_rel / 3 - u / 2, -v_rel / 3 + u / 2])
        path = np.zeros((nsteps, 3))
        for step in range(nsteps):                                  # velocity Verlet with slopes of the surface
            for half in (0, 1):
                r1, r2 = x[1] - x[0], x[2] - x[1]
                g1 = (V(r1 + hh, r2) - V(r1 - hh, r2)) / (2 * hh)
                g2 = (V(r1, r2 + hh) - V(r1, r2 - hh)) / (2 * hh)
                v += 0.5 * dt * np.array([g1, g2 - g1, -g2]) / m
                if half == 0:
                    x = x + dt * v
            path[step] = x - x.mean()
        paths[E_coll] = path
    r = np.linspace(0.85, 6.3, 260)
    R1, R2 = np.meshgrid(r, r)
    Z = (V(R1, R2) + D) * EV
    fig = plt.figure(figsize=(8.6, 3.9))
    ax = fig.add_axes([0.075, 0.155, 0.37, 0.82])
    ax.contourf(R1, R2, np.minimum(Z, 3.0), levels=np.linspace(-0.01, 3.0, 13), cmap="Greys", alpha=0.55)
    ax.contour(R1, R2, Z, levels=np.arange(0.25, 3.01, 0.25), colors=GRAY, linewidths=0.5)
    ax.plot(1.7624, 1.7624, "X", color=CARDINAL, ms=10, mec="white", mew=1, zorder=5)
    ax.set_xlim(0.85, 6.3); ax.set_ylim(0.85, 6.3); ax.set_aspect("equal"); ax.tick_params(labelsize=11.5)
    ax.set_xlabel("$r_1$: A to B ($a_0$)", fontsize=13); ax.set_ylabel("$r_2$: B to C ($a_0$)", fontsize=13)
    bx = fig.add_axes([0.50, 0.02, 0.49, 0.96]); bx.axis("off"); bx.set_xlim(-7.0, 7.0); bx.set_ylim(-2.9, 2.9)
    clock = bx.text(0, -2.5, "", ha="center", va="center", fontsize=13, color=GRAY)
    art = {}
    for E_coll, col, y in ((0.20, PURPLE, 1.2), (0.50, ORANGE, -0.9)):
        bx.text(-6.9, y + 0.9, f"{E_coll:.2f} eV", fontsize=14, color=col, ha="left", va="center")
        trace, = ax.plot([], [], color=col, lw=2.0, zorder=3)
        dot, = ax.plot([], [], "o", color=col, ms=7, mec="white", mew=0.8, zorder=4)
        bonds = [bx.plot([], [], color="k", lw=3, zorder=1)[0] for _ in range(2)]
        balls = [bx.plot([], [], "o", color=c, ms=21, zorder=2)[0] for c in ("#343a40", TEAL, TEAL)]
        names = [bx.text(0, y, s, color="white", fontsize=11.5, fontweight="bold", ha="center", va="center", zorder=3) for s in "ABC"]
        art[E_coll] = (trace, dot, bonds, balls, names, y)
    frames = np.linspace(0, nsteps - 1, 40).astype(int)

    def update(i):
        k = frames[i]
        for E_coll, (trace, dot, bonds, balls, names, y) in art.items():
            p = paths[E_coll]
            trace.set_data(p[:k + 1, 1] - p[:k + 1, 0], p[:k + 1, 2] - p[:k + 1, 1])
            dot.set_data([p[k, 1] - p[k, 0]], [p[k, 2] - p[k, 1]])
            for j in range(3):
                balls[j].set_data([p[k, j]], [y]); names[j].set_x(p[k, j])
            for j in range(2):                                      # a bond is drawn while two atoms are within 2.1 bohr
                near = p[k, j + 1] - p[k, j] < 2.1
                bonds[j].set_data([p[k, j], p[k, j + 1]] if near else [], [y, y] if near else [])
        clock.set_text(f"{k * dt * FS:.0f} fs")

    ani = FuncAnimation(fig, update, frames=len(frames), interval=110, blit=False)
    return fig, ani
h3_reaction.fps = 9


if __name__ == "__main__":
    names = sys.argv[1:] or list(REGISTRY)
    for name in names:
        fig, ani = REGISTRY[name]()
        if ani is not None:
            path = f"{OUT}/{name}.gif"
            ani.save(path, writer=PillowWriter(fps=getattr(REGISTRY[name], "fps", 15)), dpi=GIF_DPI)
            print("wrote", path)
        plt.close(fig)
