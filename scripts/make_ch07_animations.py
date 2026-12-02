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
those in "lecture 7.3".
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
    box(x4, 1.1, 2.5, 1.15, ["molecules", "bonds, molecular orbitals", "Lectures 7.3 and 7.4"], "k")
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


if __name__ == "__main__":
    names = sys.argv[1:] or list(REGISTRY)
    for name in names:
        fig, ani = REGISTRY[name]()
        if ani is not None:
            path = f"{OUT}/{name}.gif"
            ani.save(path, writer=PillowWriter(fps=getattr(REGISTRY[name], "fps", 15)), dpi=GIF_DPI)
            print("wrote", path)
        plt.close(fig)
