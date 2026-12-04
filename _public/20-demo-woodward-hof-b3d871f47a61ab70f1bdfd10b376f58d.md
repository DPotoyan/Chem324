---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Classic Recreated, the Woodward-Hoffmann Rules

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-woodward-hoffmann.ipynb)




```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.linalg import eigh
from pyscf import gto, scf, mcscf
import py3Dmol

plt.rcParams["figure.dpi"] = 150
KCAL = 23.0605                                    # one eV in kcal/mol
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
SIGNS = LinearSegmentedColormap.from_list("signs", [ORANGE, "white", TEAL])    # negative, zero, positive
```

:::{note} **What this lab does**

- Heat a cyclobutene and its ring opens to a butadiene, with the two end groups turning **the same way**. Close the ring with light instead and they turn **opposite ways**. A six-membered ring does the reverse of both. Until 1965 nobody could explain this.
- Robert Woodward and Roald Hoffmann did, with one idea: **the symmetry of each orbital is kept all along the reaction** [@woodward1965]. Hoffmann's tool was the extended Hückel method of the lab [Extended Hückel Theory](16-demo-extended-huckel.md), and this lab uses the same fifteen lines.
- **Experiment 1**: two ways to close a ring.
- **Experiment 2**: label every orbital by symmetry and follow it: a correlation diagram.
- **Experiment 3**: the energy along both paths, checked with a modern many-electron method.
- **Experiment 4**: six electrons instead of four. The rule reverses.
- **Experiment 5**: one orbital decides.
- **Experiment 6**: the same reactions with light.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program.

## The tool: extended Hückel theory

Every valence orbital of every atom is a basis function; the diagonal of $\mathbf{H}$ holds minus the ionization energies of the atoms, the off-diagonal elements are proportional to the overlaps, $H_{ij} = K\,S_{ij}\,(H_{ii} + H_{jj})/2$, and $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$ is solved once. The lab on the method explains each line.

```{code-cell} python
ZETA = {"H": 1.3, "C": 1.625}                                # Slater exponents
H_II = {"H": {"s": -13.6}, "C": {"s": -21.4, "p": -11.4}}    # eV
STO_ZETA = {"H": 1.24, "C": 1.72}                            # exponents STO-6G was made for

def slater_basis(symbol):
    """Valence Slater orbitals of an atom, each a sum of six Gaussians."""
    shells = gto.basis.load("sto-6g", symbol)
    if symbol != "H":
        shells = shells[1:]                       # leave out the 1s core
    scale = (ZETA[symbol] / STO_ZETA[symbol])**2
    return [[shell[0]] + [[a * scale, c] for a, c in shell[1:]] for shell in shells]

BASIS = {symbol: slater_basis(symbol) for symbol in ("H", "C")}

def eht(atoms, K=1.75):
    """Extended Hückel theory for a list of (symbol, (x, y, z)) in angstrom.
    Returns orbital energies (eV), coefficients, the number of electron pairs, the molecule."""
    mol = gto.M(atom=atoms, basis=BASIS, verbose=0)
    S = mol.intor("int1e_ovlp")
    h = np.array([H_II[symbol][orbital[-1]] for _, symbol, orbital, _ in mol.ao_labels(fmt=False)])
    H = K * S * (h[:, None] + h[None, :]) / 2
    np.fill_diagonal(H, h)
    E, C = eigh(H, S)
    pairs = sum(4 if symbol == "C" else 1 for symbol, _ in atoms) // 2
    return E, C, pairs, mol
```

## Experiment 1: two ways to close a ring

Butadiene, CH$_2$=CH-CH=CH$_2$, has four $\pi$ electrons in four $p$ orbitals that stand perpendicular to the plane of the molecule. To make cyclobutene the two end carbons must bond to each other. Their $p$ orbitals point the wrong way for that, so each CH$_2$ group has to **turn by 90°** about its bond. There are two ways:

- **conrotatory**: both groups turn in the same sense, as two wheels on one axle;
- **disrotatory**: they turn in opposite senses, as two gears in mesh.

The hidden cell below builds the molecule at any stage `lam` of the closure, from 0 (butadiene) to 1 (cyclobutene). Bond lengths and angles are moved in a straight line between the two molecules while the end groups turn by `90 * lam` degrees. Half of the molecule is built and the other half is made from it by a symmetry operation, which is where the two paths differ.

```{code-cell} python
:tags: [hide-input]

unit = lambda v: v / np.linalg.norm(v)
UP = np.array([0, 0, 1.0])
IMAGE = {"con": np.array([-1, 1, -1]),            # a half turn about the y axis
         "dis": np.array([-1, 1, 1])}             # a mirror: x becomes -x

def methylene(C_end, C_next, C_far, lam):
    """The two hydrogens of an end carbon, turned by 90 lam degrees about its bond."""
    back = unit((1 - lam) * unit(C_end - C_next) - lam * unit(unit(C_next - C_end) + unit(C_far - C_end)))
    half, turn = np.deg2rad(60 - 5.5 * lam), np.deg2rad(90 * lam)
    side = np.cos(turn) * np.cross(UP, back) + np.sin(turn) * UP
    return [C_end + 1.09 * (np.cos(half) * back + sign * np.sin(half) * side) for sign in (1, -1)]

def both_halves(half, mode):
    return [(symbol, tuple(p)) for symbol, p in half] + [(symbol, tuple(p * IMAGE[mode])) for symbol, p in half]

def butadiene(lam, mode):
    """Butadiene (lam = 0) on its way to cyclobutene (lam = 1); mode is "con" or "dis"."""
    d12, d23 = 1.34 + 0.17 * lam, 1.46 - 0.12 * lam          # double becomes single, single becomes double
    angle = np.deg2rad(125 - 31 * lam)
    C2 = np.array([-d23 / 2, 0, 0])
    C1 = C2 + d12 * np.array([np.cos(angle), np.sin(angle), 0])
    H2 = C2 - 1.09 * unit(unit(C1 - C2) + unit(-C2 - C2))
    Ha, Hb = methylene(C1, C2, C1 * [-1, 1, 1], lam)
    return both_halves([("C", C2), ("H", H2), ("C", C1), ("H", Ha), ("H", Hb)], mode)

def hexatriene(lam, mode):
    """Hexatriene (lam = 0), flattened, on its way to cyclohexadiene (lam = 1)."""
    d12, d23, d34 = 1.34 + 0.17 * lam, 1.46 - 0.12 * lam, 1.35 + 0.12 * lam
    angle = np.deg2rad(136 - 14 * lam)
    C3 = np.array([-d34 / 2, 0, 0])
    C2 = C3 + d23 * np.array([np.cos(angle), np.sin(angle), 0])
    C1 = C2 + d12 * np.array([np.cos(2 * angle + np.pi), np.sin(2 * angle + np.pi), 0])
    H3 = C3 - 1.09 * unit(unit(C2 - C3) + unit(-C3 - C3))
    H2 = C2 - 1.09 * unit(unit(C1 - C2) + unit(C3 - C2))
    Ha, Hb = methylene(C1, C2, C1 * [-1, 1, 1], lam)
    return both_halves([("C", C3), ("H", H3), ("C", C2), ("H", H2), ("C", C1), ("H", Ha), ("H", Hb)], mode)
```

Halfway along both paths, seen from the open side of the molecule. The two hydrogens that pointed into the opening of butadiene are drawn in orange. Drag to turn the molecules.

```{code-cell} python
def xyz(atoms):
    return f"{len(atoms)}\n\n" + "\n".join(f"{symbol} {x:.4f} {y:.4f} {z:.4f}" for symbol, (x, y, z) in atoms)

view = py3Dmol.view(viewergrid=(1, 2), width=640, height=300)
for column, mode in enumerate(("con", "dis")):
    view.addModel(xyz(butadiene(0.5, mode)), "xyz", viewer=(0, column))
    view.setStyle({"stick": {"radius": 0.12}, "sphere": {"scale": 0.22}}, viewer=(0, column))
    view.setStyle({"index": [4, 9]}, {"stick": {"radius": 0.12}, "sphere": {"scale": 0.3, "color": ORANGE}}, viewer=(0, column))
    view.addLabel("conrotatory" if mode == "con" else "disrotatory", {"fontColor": "black", "backgroundOpacity": 0, "position": {"x": 0, "y": -1.6, "z": 0}}, viewer=(0, column))
view.zoomTo()
view.rotate(65, "x")                              # look from the open side, a little from above
view.zoom(1.3)
view.show()
```

- **Conrotatory** (left): one orange hydrogen goes up, the other down. If they were methyl groups, the ring would carry them on **opposite faces**.
- **Disrotatory** (right): both go to the same side, and the ring would carry them on the **same face**.
- **So the two paths give different products**, and an experiment can tell which one the molecules took. Heated, the molecule takes the conrotatory path, and the other product is not found.
- **What each path keeps.** Through the conrotatory closure the molecule can be turned by half a turn about an axis in its plane and look the same. Through the disrotatory closure it has a mirror plane instead. At the two ends, where the molecule is flat, it has both.

## Experiment 2: follow the orbitals

A symmetry operation that leaves the molecule unchanged commutes with $\hat{H}$, so every orbital can be chosen as an eigenfunction of it too ([Lecture 3.5b](../ch03/05-hermitian-operators-and-commutators.md)). Applied twice the operation does nothing, so its eigenvalues are $+1$ and $-1$:

- **S** (symmetric): the orbital is unchanged by the operation;
- **A** (antisymmetric): it changes sign.

A program does not need to know what the orbitals look like to label them. Evaluate each orbital at a few hundred random points and at their images, and compare:

```{code-cell} python
POINTS = np.random.default_rng(1).normal(scale=3.0, size=(400, 3))        # random points around the molecule

def symmetry(mol, C, mode):
    """+1 for each orbital that the operation of this path leaves unchanged, -1 if it changes sign."""
    here = mol.eval_gto("GTOval", POINTS) @ C                             # every orbital at every point
    there = mol.eval_gto("GTOval", POINTS * IMAGE[mode]) @ C              # and at the image points
    return np.sign((here * there).sum(axis=0))

def follow(build, mode, steps=41):
    """Orbital energies and symmetry labels at every stage of a closure."""
    energies, labels = [], []
    for lam in np.linspace(0, 1, steps):
        E, C, pairs, mol = eht(build(lam, mode))
        energies.append(E)
        labels.append(symmetry(mol, C, mode))
    return np.array(energies), np.array(labels), pairs

stages = np.linspace(0, 1, 41)
paths = {mode: follow(butadiene, mode) for mode in ("con", "dis")}

for mode in ("con", "dis"):
    E, S, pairs = paths[mode]
    count = lambda row: f"{int((S[row, :pairs] > 0).sum())} S and {int((S[row, :pairs] < 0).sum())} A"
    print(f"{mode}: butadiene fills {count(0)} orbitals, cyclobutene {count(-1)}")
```

- **Conrotatory**: butadiene and cyclobutene fill the same number of S and of A orbitals.
- **Disrotatory**: they do not. Cyclobutene needs one more filled S orbital and one fewer A than butadiene has.
- An orbital cannot change its label on the way, because the symmetry is there at every stage. So on the disrotatory path one pair of electrons is in the wrong kind of orbital for the product.

To see which pair, follow the levels. The rule that does the work: **Two orbitals with the same label cannot cross** as the geometry changes: any small term couples them and they repel (the two-level problem, [Lecture 6.1](../ch06/01-variational-method.md)). Two orbitals with different labels have nothing that couples them, and cross freely. So sort the levels of each label separately and join them in order:

```{code-cell} python
:tags: [hide-input]

def diagram(ax, E, S, pairs, window=(-15.0, -4.5)):
    """Levels along the path, joined within each symmetry. Thick lines hold the electrons of the start."""
    for sign, color in ((1, TEAL), (-1, ORANGE)):
        levels = np.array([np.sort(e[s == sign]) for e, s in zip(E, S)])
        filled = int((S[0, :pairs] == sign).sum())
        for k in range(levels.shape[1]):
            if window[0] < levels[:, k].mean() < window[1]:
                ax.plot(stages, levels[:, k], color=color, lw=2.6 if k < filled else 1.0)
    ax.set_ylim(*window)
    ax.set_xlim(0, 1)
    ax.spines[["top", "right"]].set_visible(False)

fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.7), sharey=True)
for ax, mode, name in zip(axes, ("con", "dis"), ("conrotatory", "disrotatory")):
    diagram(ax, *paths[mode])
    ax.set_xticks([0, 1], ["butadiene", "cyclobutene"])
    ax.text(0.5, -4.9, name, ha="center")
axes[0].set_ylabel("orbital energy (eV)")
axes[0].plot([], [], color=TEAL, lw=2.6, label="S")
axes[0].plot([], [], color=ORANGE, lw=2.6, label="A")
axes[0].legend(frameon=False, loc="upper left", fontsize=8)
plt.tight_layout()
plt.show()
```

Teal lines are S orbitals, orange lines A orbitals. A thick line is an orbital that holds two electrons in butadiene.

- **Conrotatory**: every thick line stays low. The filled orbitals of butadiene turn smoothly into the filled orbitals of cyclobutene.
- **Disrotatory**: one thick orange line climbs through a thin teal one. A filled orbital of butadiene is heading for an **empty** orbital of cyclobutene, and an empty one comes down to take its place.
- **That crossing is the whole rule.** The electrons start in an orbital whose symmetry does not match any filled orbital of the product. The reaction is called **symmetry-forbidden**; the conrotatory one **symmetry-allowed**.

## Experiment 3: the energy along the two paths

Add up the orbital energies, two electrons in each, in two ways: with the electrons **kept** in orbitals of the symmetry they started in, and with the electrons in the **lowest** orbitals at each stage, whatever their labels.

```{code-cell} python
def fill(levels, electrons):
    """Energy of electrons placed two by two in the lowest of the given levels."""
    levels = np.sort(levels)
    full, single = divmod(electrons, 2)
    return 2 * levels[:full].sum() + single * levels[full]

def configurations(E, S, pairs):
    """Energies (eV, from the start) along a path: the starting configuration kept, its first
    excited configuration kept, and the lowest orbitals filled regardless of symmetry."""
    n_S = 2 * int((S[0, :pairs] > 0).sum())                   # electrons in S orbitals at the start
    n_A = 2 * pairs - n_S
    move = 1 if S[0, pairs - 1] > 0 else -1                   # the highest filled orbital is S: one electron S to A
    kept = np.array([fill(e[s > 0], n_S) + fill(e[s < 0], n_A) for e, s in zip(E, S)])
    excited = np.array([fill(e[s > 0], n_S - move) + fill(e[s < 0], n_A + move) for e, s in zip(E, S)])
    lowest = 2 * E[:, :pairs].sum(axis=1)
    return kept - lowest[0], excited - lowest[0], lowest - lowest[0]

for mode in ("con", "dis"):
    kept, excited, lowest = configurations(*paths[mode])
    print(f"{mode}: highest point {lowest.max():.1f} eV (lowest orbitals filled), {kept.max():.1f} eV (kept)")
```

Extended Hückel theory has no repulsion between electrons, and at the crossing two configurations have the same energy: the place where one determinant fails ([Lecture 7.3](../ch07/03-chemical-bond.md)). A modern check: `CASSCF`, which takes the four electrons that change and distributes them in every possible way among four orbitals, optimizing the orbitals as well. It is run on the same geometries.

```{code-cell} python
def casscf(atoms, electrons=4, orbitals=4, basis="6-31g"):
    """Energy (hartree) with the active electrons distributed in every way over the active orbitals."""
    start = scf.RHF(gto.M(atom=atoms, basis=basis, verbose=0)).run()
    solver = mcscf.CASSCF(start, orbitals, electrons)
    solver.verbose = 0
    return solver.kernel()[0]

coarse = np.linspace(0, 1, 11)
modern = {mode: np.array([casscf(butadiene(lam, mode)) for lam in coarse]) for mode in ("con", "dis")}
modern = {mode: (E - modern["con"][0]) * 627.5095 for mode, E in modern.items()}       # kcal/mol from butadiene
print(f"highest point, conrotatory {modern['con'].max():.0f} kcal/mol, disrotatory {modern['dis'].max():.0f} kcal/mol")
```

```{code-cell} python
:tags: [hide-input]

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.5))
for mode, color in (("con", TEAL), ("dis", CARDINAL)):
    kept, excited, lowest = configurations(*paths[mode])
    ax.plot(stages, kept * KCAL, color=color, lw=1.2, ls="--")
    ax.plot(stages, lowest * KCAL, color=color, lw=2.2, label="conrotatory" if mode == "con" else "disrotatory")
    ax2.plot(coarse, modern[mode], "o-", color=color, lw=2.2, ms=4)
ax.set_ylim(-10, 160)
ax.set_ylabel("energy (kcal/mol)")
ax.legend(frameon=False, loc="upper left")
for a, name in ((ax, "extended Hückel"), (ax2, "CASSCF")):
    a.set_xticks([0, 1], ["butadiene", "cyclobutene"])
    a.text(0.5, 0.03, name, transform=a.transAxes, ha="center", color=GRAY)
    a.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

Solid lines: the lowest orbitals filled. Dashed line: the starting configuration kept (for the conrotatory path the two coincide).

- **The disrotatory path is higher** in both methods, by about 30 kcal/mol in extended Hückel theory and 10 kcal/mol in the many-electron calculation. At 400 K a difference of 10 kcal/mol slows a reaction 300 000 times.
- **The forbidden path has a cusp** where the configuration changes. Kept on its own configuration (dashed), the molecule would climb to a doubly excited state of cyclobutene. The real state switches configuration near the top: an avoided crossing between two many-electron states.
- **"Forbidden" means a high barrier**, not an impossibility, the same sense as for the forbidden transitions of [Lecture 6.3](../ch06/03-time-dependent-perturbation-and-selection-rules.md).
- **Do not read the heights as activation energies.** The path is a straight-line guess, not the easiest way over; the measured barrier for opening cyclobutene is about 33 kcal/mol. The difference between the two paths is the result, and both methods agree on its sign.

## Experiment 4: six electrons

Hexatriene has three double bonds and six $\pi$ electrons, and closes to cyclohexadiene. (The real molecule twists to keep its inner hydrogens apart; here it is kept flat so that the symmetry operations stay easy to see.)

```{code-cell} python
paths6 = {mode: follow(hexatriene, mode) for mode in ("con", "dis")}

for mode in ("con", "dis"):
    kept, excited, lowest = configurations(*paths6[mode])
    print(f"{mode}: highest point {lowest.max():.1f} eV (lowest orbitals filled), {kept.max():.1f} eV (kept)")
```

```{code-cell} python
:tags: [hide-input]

fig, axes = plt.subplots(1, 3, figsize=(8.4, 3.5), gridspec_kw={"width_ratios": [1, 1, 1.1]})
for ax, mode, name in zip(axes, ("con", "dis"), ("conrotatory", "disrotatory")):
    diagram(ax, *paths6[mode], window=(-14.2, -4.5))
    ax.set_xticks([0, 1], ["triene", "ring"])
    ax.text(0.5, -4.9, name, ha="center")
axes[0].set_ylabel("orbital energy (eV)")
axes[1].set_yticklabels([])
ax = axes[2]
for mode, color in (("con", TEAL), ("dis", CARDINAL)):
    kept, excited, lowest = configurations(*paths6[mode])
    ax.plot(stages, kept * KCAL, color=color, lw=1.2, ls="--")
    ax.plot(stages, lowest * KCAL, color=color, lw=2.2, label="conrotatory" if mode == "con" else "disrotatory")
ax.set_ylim(-10, 160)
ax.set_xticks([0, 1], ["triene", "ring"])
ax.set_ylabel("energy (kcal/mol)")
ax.legend(frameon=False, loc="upper left", fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Everything is reversed.** Now the conrotatory path has the crossing and the high energy, and the disrotatory path is smooth.
- **One more filled orbital did it.** The $\pi$ orbitals of a chain alternate S, A, S, A going up. With two filled the top one has one label; with three filled, the other.

## Experiment 5: one orbital decides

The orbital that rises or falls is the highest filled one. Look at it two-fifths of the way along each path, on the plane that contains the two end carbons and stands perpendicular to the molecule:

```{code-cell} python
:tags: [hide-input]

def top_orbital_map(ax, build, mode, lam=0.4):
    """The highest filled orbital on the vertical plane through the two end carbons."""
    atoms = build(lam, mode)
    E, C, pairs, mol = eht(atoms)
    carbons = np.array([p for symbol, p in atoms if symbol == "C"])
    end = carbons[np.argmax(carbons[:, 1])]                               # an end carbon: largest y
    side, height = np.linspace(-2.6, 2.6, 121), np.linspace(-2.0, 2.0, 101)
    X, Zg = np.meshgrid(side, height, indexing="ij")
    points = np.column_stack([X.ravel(), np.full(X.size, end[1]), Zg.ravel()]) / 0.529177
    values = (mol.eval_gto("GTOval", points) @ C[:, pairs - 1]).reshape(X.shape)
    top = 0.8 * np.abs(values).max()
    ax.contourf(X, Zg, np.clip(values, -top, top), levels=np.linspace(-top, top, 14), cmap=SIGNS)
    ax.plot([-abs(end[0]), abs(end[0])], [0, 0], "o", color="k", ms=4)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])

fig, axes = plt.subplots(2, 2, figsize=(6.4, 4.6))
for row, (build, name) in enumerate(((butadiene, "butadiene"), (hexatriene, "hexatriene"))):
    for column, mode in enumerate(("con", "dis")):
        top_orbital_map(axes[row, column], build, mode)
        axes[row, column].text(-2.5, 1.6, f"{name}, {'conrotatory' if mode == 'con' else 'disrotatory'}", fontsize=8)
plt.tight_layout()
plt.show()
```

The black dots are the two end carbons, seen from the open side of the molecule. Teal is positive, orange negative.

- **In flat butadiene** the highest filled orbital, $\psi_2$, has one node in the middle of the chain, so the $p$ orbitals on the two ends have **opposite** signs: the positive lobe is up on one end and down on the other.
- **Turn both the same way** (top left) and a lobe of one end swings toward a lobe of the same sign on the other: the two merge between the carbons, the new bond starts to form, and the orbital goes down in energy.
- **Turn them opposite ways** (top right) and lobes of opposite sign face each other, with a node between the carbons. The orbital is antibonding where the bond should form, and it goes up.
- **Hexatriene**: its highest filled orbital, $\psi_3$, has two nodes, so the end lobes have the **same** sign. The same reasoning now favors turning opposite ways.

This is the shortcut chemists use: look at the two ends of the highest filled orbital. With Hückel's formula for a chain of $N$ carbons (Lecture 7.4), orbital $\psi_k$ has $k - 1$ nodes, and the ends have the same sign when $k$ is odd.

## Experiment 6: with light

Light lifts one electron from the highest filled orbital to the lowest empty one. `configurations` already returned the energy of that excited configuration, with the electrons kept in orbitals of their symmetry:

```{code-cell} python
:tags: [hide-input]

fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.5), sharey=True)
for ax, group, ends in zip(axes, (paths, paths6), (("butadiene", "cyclobutene"), ("hexatriene", "cyclohexadiene"))):
    for mode, color in (("con", TEAL), ("dis", CARDINAL)):
        kept, excited, lowest = configurations(*group[mode])
        ax.plot(stages, kept * KCAL, color=color, lw=1.2, ls="--")
        ax.plot(stages, excited * KCAL, color=color, lw=2.2, label="conrotatory" if mode == "con" else "disrotatory")
    ax.set_xticks([0, 1], ends)
    ax.set_ylim(-10, 260)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("energy (kcal/mol)")
axes[0].legend(frameon=False, loc="upper left")
plt.tight_layout()
plt.show()
```

Solid lines: one electron excited. Dashed lines: the ground configuration of Experiments 3 and 4.

- **The preference turns around.** For butadiene the excited configuration runs smoothly along the disrotatory path and climbs steeply along the conrotatory one. For hexatriene it is the other way.
- **Why**: the excited electron sits in the orbital with the opposite label. On the path where the ground configuration was heading for the wrong product orbitals, the excited one finds the right ones.
- **Where the solid and dashed lines of one color meet** (the level crossing of Experiment 2), the excited molecule can drop to the ground state and finish the reaction.

All four cases in one table:

| $\pi$ electrons | example | with heat | with light |
|---|---|---|---|
| 4, 8, ... ($4n$) | butadiene to cyclobutene | conrotatory | disrotatory |
| 6, 10, ... ($4n + 2$) | hexatriene to cyclohexadiene | disrotatory | conrotatory |

- **These are the Woodward-Hoffmann rules** for ring closures and openings. Diagrams like those of Experiments 2 and 4 were introduced the same year by Longuet-Higgins and Abrahamson [@longuet1965]. The same argument, a level crossing or none, sorts cycloadditions (why two ethylenes do not join on heating while a diene and an ethylene do) and the shifts of hydrogen atoms along chains.
- **In the body**: vitamin D forms in skin when ultraviolet light opens a six-membered ring of 7-dehydrocholesterol. Six electrons, light: the opening is conrotatory, and the shape of the product follows from that.
- **What made it a classic**: a yes-or-no prediction about the outcome of a reaction, from the symmetry of orbitals alone. No energy had to be computed accurately. Hoffmann shared the 1981 Nobel Prize in Chemistry with Kenichi Fukui, who had reached the frontier-orbital view of Experiment 5.

## Your turn

1. **Two electrons fewer.** Take two electrons out of butadiene: `configurations(E, S, pairs - 1)` for both paths. Which closure keeps its configuration now? Two $\pi$ electrons are the case $4n + 2$ with $n = 0$: does the table hold?
2. **Eight electrons.** Without building octatetraene, predict how it closes on heating. Write the Hückel matrix of a chain of eight carbons (ones next to the diagonal, Lecture 7.4), find the highest filled orbital with `np.linalg.eigh`, and look at the signs of its two end coefficients.
3. **Does the constant matter?** Hoffmann's $K = 1.75$ is a choice. Change the default in `eht` to 1.5 and to 2.0 and redraw the two diagrams of Experiment 2. What changes, and what cannot change?
4. **Where the substituents go.** Print the positions of the two orange hydrogens (atoms 4 and 9 of `butadiene(1.0, mode)`) for both paths. On which faces of the ring do they end? Run the film backwards: which hexadiene, (E,E) or (E,Z), does *cis*-3,4-dimethylcyclobutene give on heating?
5. **A modern check for six electrons.** Compute `casscf(hexatriene(0.55, mode), electrons=6, orbitals=6, basis="sto-3g")` for both paths. Does the many-electron calculation agree that the preference is reversed?
