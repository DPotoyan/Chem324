---
kernelspec:
  name: python3
  display_name: Python 3
---

# The Chemical Bond

:::{note} **What you need to know**

- Nuclei are thousands of times heavier than electrons. Fix them at a distance $R$, solve for the electrons, and repeat: the energy $E(R)$ is the **potential energy curve** of the molecule. This is the **Born-Oppenheimer approximation**.
- The simplest molecule, H$_2^+$, is treated with the linear variational method and two functions, a 1s orbital on each nucleus. The result is the two-level problem of Lecture 6.1: a **bonding** orbital $1s_A + 1s_B$, lowered, and an **antibonding** orbital $1s_A - 1s_B$, raised.
- The bonding orbital piles electron density between the nuclei; the antibonding orbital has a node there. Its energy curve has a minimum: a bond.
- Molecules are built like atoms: fill the **molecular orbitals** two electrons at a time. The **bond order** is half the difference between bonding and antibonding electrons.
- One determinant describes H$_2$ well near its bond length and badly when the bond is stretched: the electrons of a breaking bond are strongly correlated.
- Two different atoms give the two-level problem with a gap. The bonding orbital sits mostly on the atom of lower energy: a **polar bond**. Atomic orbitals that find no partner stay on their atom as **lone pairs**.

:::

### Nuclei are slow: the Born-Oppenheimer approximation

A molecule adds something an atom did not have: more than one nucleus, and so a shape. The nuclei move too, but slowly. A proton is 1836 times heavier than an electron, and at the same energy it moves about 40 times more slowly. While a nucleus creeps, the electrons go around many times and are always adjusted to where the nuclei are.

:::{important} **The Born-Oppenheimer approximation**

$$
\hat{H}_{\text{el}}\,\psi(\vec{r}; R) = E(R)\,\psi(\vec{r}; R)
$$

- Hold the nuclei still at the distance $R$ and solve for the electrons alone
- $\hat{H}_{\text{el}}$: kinetic energy of the electrons, every attraction and repulsion, including the repulsion between the nuclei
- $E(R)$, found for each $R$ in turn, is the **potential energy curve** on which the nuclei then move
:::

- **This is the curve of Chapter 4.** The parabola of the harmonic oscillator and the Morse curve of [Lecture 4.3](../ch04/03-molecular-vibrations.md) were given there without a source. They are $E(R)$: the electrons hold the nuclei together, and the nuclei vibrate in the well the electrons make.
- **Its minimum is the bond.** The position of the minimum is the bond length $R_e$ and its depth the bond energy $D_e$.
- **The same step serves for any molecule**, with a surface in place of a curve.

### The simplest molecule: H$_2^+$

#### Two functions, two levels

Two protons a distance $R$ apart and one electron. In atomic units, with $r_A$ and $r_B$ the distances of the electron from the two nuclei:

$$
\hat{H}_{\text{el}} = -\frac{1}{2}\nabla^2 - \frac{1}{r_A} - \frac{1}{r_B} + \frac{1}{R}
$$

When the electron is near nucleus A it is nearly in a hydrogen 1s orbital, and likewise near B. That suggests the trial function of the linear variational method ([Lecture 6.1](../ch06/01-variational-method.md)) with two basis functions, a 1s orbital centered on each nucleus:

$$
\psi = c_A\,1s_A + c_B\,1s_B
$$

A molecular orbital written this way is called a **linear combination of atomic orbitals** (LCAO). The matrix problem is $2\times2$, with three numbers that depend on $R$:

| symbol | integral | meaning |
| :-- | :-- | :-- |
| $\alpha$ | $\langle 1s_A\vert\hat{H}_{\text{el}}\vert 1s_A\rangle$ | energy of the electron on one atom, with the other nucleus nearby |
| $\beta$ | $\langle 1s_A\vert\hat{H}_{\text{el}}\vert 1s_B\rangle$ | the coupling between the two atoms; negative |
| $S$ | $\langle 1s_A\vert 1s_B\rangle$ | the overlap of the two orbitals, between 0 and 1 |

The two atoms are identical, so the two diagonal elements are equal: this is the two-level problem with **equal levels**, with one addition. The two functions are not orthogonal, so the overlap $S$ appears.

:::{important} **Bonding and antibonding orbitals**

$$
E_\pm = \frac{\alpha \pm \beta}{1 \pm S}, \qquad \psi_\pm = \frac{1s_A \pm 1s_B}{\sqrt{2\,(1 \pm S)}}
$$

- $\beta$ is negative, so $\psi_+$ is the lower state, the **bonding** orbital
- $\psi_-$ is the **antibonding** orbital
- Equal levels mix half and half, as in Lecture 6.1
:::

```{code-cell} python
:tags: [hide-input]
# synced: h2plus_orbitals
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. H$_2^+$ along the line through the nuclei A and B, at $R = 2\,a_0$. Top: the two 1s orbitals (dashed) and their sum and difference. Bottom: the densities, with the average of the two atomic densities for comparison (dashed).

- **The sum builds up between the nuclei.** Squaring $1s_A + 1s_B$ gives the two atomic densities plus a cross term $2\cdot1s_A\,1s_B$, which is large where both orbitals are. This is constructive interference, as for the waves of [Chapter 2](../ch02/01-waves.md). An electron between the nuclei is attracted by both.
- **The difference has a node halfway.** The cross term is now negative and removes density from between the nuclei, which are left to repel each other.
- **Antibonding costs more than bonding gains.** $E_-$ is divided by the smaller number $1 - S$.

#### The energy curve

All three integrals can be done by hand for 1s orbitals:

:::{tip} **Going further: the three integrals**
:class: dropdown

In atomic units, with $E_{1s} = -\frac{1}{2}$:

$$
S = e^{-R}\left(1 + R + \tfrac{1}{3}R^2\right)
$$

$$
\alpha = -\tfrac{1}{2} - j + \frac{1}{R}, \qquad j = \frac{1}{R}\left[1 - (1 + R)\,e^{-2R}\right]
$$

$$
\beta = -\tfrac{1}{2}S - k + \frac{S}{R}, \qquad k = (1 + R)\,e^{-R}
$$

$j$ is the attraction of the electron cloud of atom A to nucleus B. $k$ is the attraction of the overlap cloud $1s_A\,1s_B$ to a nucleus; it is the part of $\beta$ that makes the bond.
:::

```{code-cell} python
import numpy as np

R = np.linspace(1, 8, 7001)                           # distance between the nuclei, in bohr
S = np.exp(-R) * (1 + R + R**2 / 3)                   # overlap
j = (1 - (1 + R) * np.exp(-2 * R)) / R
k = (1 + R) * np.exp(-R)
alpha = -0.5 - j + 1 / R
beta = -0.5 * S - k + S / R

E_bond = (alpha + beta) / (1 + S)                     # the bonding curve, in hartree
i = E_bond.argmin()
print(f"minimum at R = {R[i]:.2f} bohr = {52.92 * R[i]:.0f} pm")
print(f"depth below H + H+: {27.211 * (-0.5 - E_bond[i]):.2f} eV     overlap there: {S[i]:.2f}")
```

```{code-cell} python
:tags: [hide-input]
# synced: h2plus_curve
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The energy of H$_2^+$ against the distance between the nuclei, measured from a hydrogen atom and a distant proton. Teal and orange: the bonding and antibonding orbitals built from two 1s functions. Dashed: the exact curve.

- **The bonding curve has a minimum.** Two fixed atomic orbitals are enough to predict a bond, 1.76 eV deep at 2.49 $a_0$.
- **The antibonding curve has none.** An electron in $\psi_-$ pushes the nuclei apart at every distance.
- **The numbers are rough**: the true values are 2.79 eV and 2.00 $a_0$. The remedy is that of Lecture 6.1, more freedom in the trial function. Letting the 1s orbitals shrink, with an exponent of 1.24 in place of 1, gives 2.35 eV at 2.00 $a_0$; adding a $2p$ function on each atom, so that the orbitals can lean toward each other, gives 2.73 eV.

### Filling molecular orbitals: H$_2$ and its neighbors

#### Two electrons in the bonding orbital

Hydrogen, H$_2$, has two electrons. Treat it as helium was treated: put both in the lowest orbital, here the bonding orbital, written $\sigma$, with opposite spins. The wavefunction is a Slater determinant ([Lecture 7.1](01-multi-electron-atoms.md)):

$$
\Psi = \sigma(1)\,\sigma(2)\times\frac{1}{\sqrt{2}}\left[\alpha(1)\,\beta(2) - \beta(1)\,\alpha(2)\right]
$$

The best such orbital is found by the Hartree-Fock loop of [Lecture 7.2](02-hartree-fock.md), with basis functions on both nuclei. An orbital that extends over the whole molecule is a **molecular orbital** (MO). The antibonding orbital is written $\sigma^*$.

```{code-cell} python
:tags: [hide-input]
# synced: mo_ladders
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The same two orbitals filled with one to four electrons, with the bond order and the measured bond energy.

:::{important} **Bond order**

$$
\text{bond order} = \frac{n_{\text{bonding}} - n_{\text{antibonding}}}{2}
$$

- $n$: the number of electrons in bonding and in antibonding orbitals
- 1 is a single bond, 0 is no bond
:::

| | electrons | bond order | bond length | bond energy |
| :-- | :-: | :-: | :-: | :-: |
| H$_2^+$ | 1 | $\frac{1}{2}$ | 106 pm | 2.79 eV |
| H$_2$ | 2 | 1 | 74 pm | 4.75 eV |
| He$_2^+$ | 3 | $\frac{1}{2}$ | 108 pm | 2.47 eV |
| He$_2$ | 4 | 0 | none | not bound |

- **A second bonding electron shortens and strengthens the bond.** The energy is less than doubled, because the two electrons repel each other.
- **A filled antibonding orbital cancels a filled bonding one**, and a little more. Two helium atoms do not bind. Take one electron away and they do.
- **The Pauli principle decides chemistry here.** Helium is inert because its third and fourth electrons would have to go into $\sigma^*$.

:::{note} **Example: which of these exist?**

Predict the bond order of HeH$^+$, H$_2^-$ and Li$_2$.

- **HeH$^+$** has two electrons, both in the bonding orbital: bond order 1. It exists, bound by 2.0 eV, and was the first molecule to form in the early universe.
- **H$_2^-$** has three electrons, two bonding and one antibonding: bond order $\frac{1}{2}$, like He$_2^+$. The extra electron is so weakly held that the ion sheds it almost at once.
- **Li$_2$**: each atom brings $1s^2\,2s$. The four 1s electrons fill a bonding and an antibonding orbital and cancel. The two 2s electrons fill the bonding orbital made from $2s_A + 2s_B$: bond order 1. Li$_2$ is a known molecule, bound by 1.1 eV with a long bond of 267 pm, as expected of the large 2s orbitals.
:::

#### Where one determinant fails

```{code-cell} python
:tags: [hide-input]
# synced: h2_dissociation
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The energy of H$_2$ as the nuclei are pulled apart, measured from two hydrogen atoms. Orange: one determinant, both electrons in the bonding orbital (Hartree-Fock). Black: the exact energy in the same basis.

Near the bond length the two curves run side by side, 1.1 eV apart: the correlation energy of an electron pair. As the bond stretches, one determinant goes badly wrong. Multiply out the space part to see why:

$$
\sigma(1)\,\sigma(2) \propto \left[1s_A(1) + 1s_B(1)\right]\left[1s_A(2) + 1s_B(2)\right]
$$

$$
= \underbrace{1s_A(1)\,1s_B(2) + 1s_B(1)\,1s_A(2)}_{\text{one electron on each atom}} + \underbrace{1s_A(1)\,1s_A(2) + 1s_B(1)\,1s_B(2)}_{\text{both on the same atom}}
$$

- **Half of the wavefunction is ionic.** With both electrons in the same orbital and no correlation between them, they are as likely to be found on the same atom, H$^-$ and H$^+$, as on different ones.
- **At the bond length that does little harm**; at large distance it is absurd. Two separated hydrogen atoms each keep one electron.
- **The cure is a second determinant**, with both electrons in $\sigma^*$. Mixing the two is a two-level problem, and the mixture removes the ionic part at large $R$. This is the configuration interaction of Lecture 7.2 in its smallest form.

### Unequal partners: the polar bond

In HF or LiH the two atoms differ, and their orbitals have different energies before they mix: $\alpha_A \neq \alpha_B$. This is the two-level problem with a gap, $\Delta E = \alpha_B - \alpha_A$, and the widget of Lecture 6.1 serves as it stands. Read $f_1$ and $f_2$ as the orbitals of the two atoms.

:::{anywidget} ../widgets/two_level.mjs
{"gap": 0, "coupling": 0.6}
:::

- **Zero gap is the covalent bond** of H$_2$: each molecular orbital is half on each atom.
- **Open the gap.** The bonding orbital, the lower one, moves onto the atom whose orbital lies lower. Its two electrons spend more time there, and the bond is **polar**.
- **A large gap is the ionic limit.** The bonding orbital is almost purely the lower atomic orbital: an electron has been handed over.

#### H$_2$, HF and LiH side by side

```{code-cell} python
:tags: [hide-input]
# synced: polar_bonds
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Top: the two atomic levels that make the bond, and the bonding ($\sigma$) and antibonding ($\sigma^*$) orbitals they give, for H$_2$, HF and LiH. Bottom: the density of the two electrons in $\sigma$. Levels from extended Hückel theory ([lab](../demos/16-demo-extended-huckel.md)).

- **The bonding orbital sits just below the lower of the two atomic levels, and looks like it.** In H$_2$ the levels are equal and the cloud is shared. In HF the fluorine 2p orbital, at $-17.4$ eV, lies below the hydrogen 1s, at $-13.6$ eV, and the cloud is the fluorine orbital reaching toward hydrogen. In LiH hydrogen is the lower partner, since lithium's 2s is at $-5.4$ eV, and the cloud sits on hydrogen: Li$^{\delta+}$H$^{\delta-}$.
- **The antibonding orbital goes to the other atom.** It is empty in all three molecules.
- **The dipole moment measures the lean.** One whole electron moved across the bond would give $e R_e$: 4.40 D for HF and 7.66 D for LiH. The measured moments are 1.83 D and 5.88 D, which is 42% and 77% of that. HF is a polar covalent bond; LiH is most of the way to Li$^+$H$^-$. The dipole of HF is what lets it absorb in the microwave and infrared ([Lecture 4.5](../ch04/05-rigid-rotor.md)).
- **Only the bond is drawn.** Fluorine's other six valence electrons come next.

#### All eight valence electrons of HF

Fluorine brings a 2s orbital and three 2p orbitals, hydrogen its 1s: five atomic orbitals, so five molecular orbitals. Take the bond along $z$.

```{code-cell} python
:tags: [hide-input]
# synced: hf_mo
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Left: the valence orbitals of HF between the atomic levels of H and F, with its eight valence electrons. A dashed line is darker when that atomic orbital has a larger share. Right: the bonding and the antibonding orbital on a plane through the nuclei; teal and orange are the two signs of the wavefunction. Heights show the order of the levels only.

- **Fluorine's 2s orbital is too deep to mix.** At $-40$ eV it is 26 eV below the hydrogen 1s, and distant levels barely mix. It stays a pair of electrons on fluorine.
- **Two of fluorine's 2p orbitals have no partner.** $2p_x$ and $2p_y$ stand sideways to the bond, a positive lobe on one side and a negative lobe on the other. The hydrogen 1s overlaps both lobes equally, the two parts cancel, and with no overlap there is no coupling. They stay as they are: **nonbonding** orbitals, two more pairs on fluorine.
- **Only $2p_z$ and the hydrogen 1s mix.** They give the bonding orbital, filled and mostly on fluorine, and the antibonding orbital, empty and mostly on hydrogen.
- **The count is that of the Lewis structure.** Two electrons in a bonding orbital and none in an antibonding one: bond order 1. Six more in three lone pairs on fluorine.

Hydrogen fluoride needed five atomic orbitals, though only two of them mixed. [Lecture 7.4](04-molecular-orbitals.md) lets many orbitals on many atoms mix at once.

:::{seealso} Computational lab
[The hydrogen molecule ion](../demos/12-demo-h2plus.md) computes these curves in a Colab notebook. [From a Bond to a Molecule](../demos/13-demo-bonds-and-molecules.md) pulls H$_2$ apart with one determinant and with all of them, and finds the attraction between two argon atoms. [The Reaction H + H$_2$](../demos/15-demo-h-plus-h2.md) turns the curve $E(R)$ into a surface for three atoms and follows a reaction across it. [The Heitler-London Bond](../demos/17-demo-heitler-london.md) recreates the 1927 calculation of H$_2$ and sets valence bond against molecular orbitals; [The First Potential Energy Surface](../demos/19-demo-leps-surface.md) builds a reaction surface from that picture with one formula.
:::

### Problems

#### Problem 1: Density between the nuclei

For H$_2^+$ at $R = 2\,a_0$ the overlap is $S = 0.586$. At the midpoint between the nuclei the two 1s orbitals are equal, $1s_A = 1s_B = a$. (a) Find the density of the bonding orbital at the midpoint in terms of $a^2$. (b) Compare it with the average of the two atomic densities. (c) Do the same for the antibonding orbital.

:::{admonition} **Solution**
:class: dropdown solution

(a) $\psi_+ = (1s_A + 1s_B)/\sqrt{2(1 + S)}$, and at the midpoint the numerator is $2a$:

$$
|\psi_+|^2 = \frac{4a^2}{2\,(1 + S)} = \frac{2a^2}{1.586} = 1.26\,a^2
$$

(b) The average of the atomic densities is $\frac{1}{2}(a^2 + a^2) = a^2$. The bonding orbital has 26% more density at the midpoint than two atoms that merely sit side by side. The surplus is taken from the far sides of the nuclei, since the total is still one electron.

(c) For $\psi_-$ the numerator is $a - a = 0$: no density at all at the midpoint. The antibonding orbital has a nodal plane halfway between the nuclei.
:::

#### Problem 2: The antibonding curve

Add the antibonding energy $(\alpha - \beta)/(1 - S)$ to the numpy cell. (a) Verify that it lies above the energy of H + H$^+$ at every distance. (b) At the bond length of the bonding curve, how far above the bonding orbital is it? What wavelength of light would lift the electron from $\psi_+$ to $\psi_-$? (c) What happens to the molecule after such an absorption?

#### Problem 3: Covalent and ionic

(a) Multiply out $\sigma(1)\,\sigma(2)$ with $\sigma \propto 1s_A + 1s_B$ and sort the four terms into covalent and ionic. (b) At large $R$ the energy of this function is the average of its covalent and ionic halves. Using $E(\text{H}) = -0.5\,E_h$ and the Hartree-Fock value $E(\text{H}^-) = -0.488\,E_h$, estimate the limit and compare with the figure. (c) What single change to the wavefunction would remove the error?

:::{admonition} **Solution**
:class: dropdown solution

(a) $[1s_A(1) + 1s_B(1)][1s_A(2) + 1s_B(2)]$ has four terms. $1s_A(1)1s_B(2)$ and $1s_B(1)1s_A(2)$ put one electron on each atom: covalent. $1s_A(1)1s_A(2)$ and $1s_B(1)1s_B(2)$ put both on one atom: ionic, H$^-$H$^+$ and H$^+$H$^-$. All four have the same weight, so the wavefunction is half covalent and half ionic at every distance.

(b) Far apart the covalent half has the energy of two atoms, $-1.000\,E_h$, and the ionic half that of a proton and a hydride ion, $0 - 0.488 = -0.488\,E_h$. The average is $-0.744\,E_h$, which is $0.256\,E_h = 7.0$ eV above two hydrogen atoms. The orange curve in the figure is heading for that region: it has reached 6.2 eV at 9 $a_0$ and is still climbing, held down for now by the attraction $-1/R$ between the two ions. It ends somewhat above 7.0 eV, because one orbital cannot suit a hydrogen atom and a hydride ion at once.

(c) Drop the ionic terms at large distance. Keeping only the covalent pair is the **valence bond** function of Heitler and London; in the language of molecular orbitals the same thing is achieved by mixing in the determinant with both electrons in $\sigma^*$, with a coefficient that grows as the bond stretches.
:::

#### Problem 4: Zero-point energy and isotopes

The potential energy curve of H$_2$ has the depth $D_e = 4.75$ eV, and the molecule vibrates at $\tilde{\nu} = 4401$ cm$^{-1}$. (a) Find the zero-point energy in eV and the energy $D_0$ actually needed to break the bond ([Lecture 4.2](../ch04/02-quantum-harmonic-oscillator.md)). (b) In the Born-Oppenheimer approximation, which of $D_e$, $R_e$, $\tilde{\nu}$ and $D_0$ are the same for D$_2$? (c) Estimate $\tilde{\nu}$ and $D_0$ for D$_2$. Which bond is harder to break?

#### Problem 5: Counting bond orders

Using one bonding and one antibonding orbital for each pair of atomic orbitals, find the bond order of (a) He$_2^{2+}$, (b) Be$_2$, with atoms $1s^2\,2s^2$, and (c) LiH. For each, say whether a bond is expected.

:::{admonition} **Solution**
:class: dropdown solution

(a) He$_2^{2+}$ has two electrons, both in $\sigma$: bond order 1, the same as H$_2$. The two nuclei repel strongly, so the ion is not stable overall, but its curve does have a minimum: it lives long enough to be observed.

(b) Be$_2$: eight electrons. The four 1s electrons fill $\sigma$ and $\sigma^*$ of the 1s pair, and the four 2s electrons fill $\sigma$ and $\sigma^*$ of the 2s pair: bond order $(4 - 4)/2 = 0$. No bond is expected, and beryllium is indeed a metal that does not form Be$_2$ molecules in any quantity. Experiment finds a very weak attraction, 0.1 eV, which comes from mixing with the 2p orbitals.

(c) LiH: four electrons. Two stay in lithium's 1s orbital, which is far too low and too small to mix with anything. The other two fill the bonding combination of Li 2s and H 1s: bond order 1. LiH is a stable molecule, bound by 2.5 eV.
:::

#### Problem 6: A polar bond in numbers

Model the bond of HF as a two-level problem with orthogonal orbitals: $\alpha_{\text{H}} = -13.6$ eV, $\alpha_{\text{F}} = -17.4$ eV and a coupling of $-3.0$ eV. (a) Find the energies of the bonding and antibonding orbitals from the formula of Lecture 6.1. (b) The bonding orbital is $\cos\theta\,f_{\text{F}} + \sin\theta\,f_{\text{H}}$ with $\tan2\theta = 2|v|/\Delta E$. Find the fraction of each of its electrons on fluorine. (c) With two electrons in it, what net charge does this leave on hydrogen? (d) Repeat with the gap doubled. Which way does the bond go?
