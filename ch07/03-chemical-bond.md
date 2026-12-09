---
kernelspec:
  name: python3
  display_name: Python 3
---

# Bonding and Molecular Orbitals

:::{note} **What you need to know**

- Nuclei are thousands of times heavier than electrons. Fix them, solve for the electrons, and repeat: the energy $E(R)$ is the **potential energy curve** of the molecule. This is the **Born-Oppenheimer approximation**.
- A **molecular orbital** is a one-electron wavefunction spread over the molecule. Written as a mixture of atomic orbitals it is found from the matrix problem of Lecture 6.1. Two 1s orbitals give a **bonding** orbital $1s_A + 1s_B$, lowered, and an **antibonding** orbital $1s_A - 1s_B$, raised.
- Atomic orbitals are the language for understanding. Programs compute the same orbitals from many **Gaussian functions** on each atom, and the pictures survive the better calculation.
- Molecules are built like atoms: fill the molecular orbitals two electrons at a time. The **bond order** is half the difference between bonding and antibonding electrons. The diagram of levels with its electrons is a **molecular orbital diagram**.
- p orbitals overlap head-on ($\sigma$) or side by side ($\pi$). Filling the levels explains the triple bond of N$_2$ and why O$_2$ is a magnet.
- Unequal atoms give orbitals that lean toward the atom of lower energy, and orbitals with no partner stay on their atom as **lone pairs**.
- In a conjugated molecule the $\pi$ orbitals spread over every carbon and look like standing waves. The gap between the highest filled and the lowest empty orbital shrinks as the chain grows, and sets the color.
- With three atoms the curve $E(R)$ becomes a **surface**, and a chemical reaction is the motion of the nuclei across it, over a saddle.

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
- **The same step serves for any molecule**, with a surface in place of a curve. The [last section](#from-a-curve-to-a-surface) follows a reaction across one.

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

### Atomic orbitals for insight, Gaussians for numbers

Two 1s orbitals explained the bond. They did not give its numbers, and no program uses them. The 1s orbital $e^{-r}$ makes the integrals between three or four atoms very hard, while a Gaussian $e^{-ar^2}$ makes them easy: the product of two Gaussians on different atoms is one Gaussian between them. So programs build every orbital from Gaussians, the basis functions $f_\mu$ of [Lecture 7.2](02-hartree-fock.md).

```{code-cell} python
:tags: [hide-input]
# synced: gaussian_orbital
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Left: a hydrogen 1s orbital (black), the three Gaussians of a small basis set (dashed) and their sum (teal). Right: the bonding orbital of H$_2$ along the bond. Dashed: $1s_A + 1s_B$. Teal: the Hartree-Fock orbital, built from 32 Gaussians.

- **A few Gaussians imitate an atomic orbital.** Three already follow the 1s orbital everywhere except at the nucleus, where a Gaussian is flat and the true orbital has a cusp. More Gaussians close the gap, as in [Lecture 6.1](../ch06/01-variational-method.md).
- **The computed orbital looks like the simple one.** It is higher between and near the nuclei and falls off faster outside: the atoms have shrunk a little on forming the bond. The shape, the lack of a node, and the build-up between the nuclei are those of $1s_A + 1s_B$.
- **Two jobs, two languages.** Atomic orbitals say what a molecular orbital *is*: which atoms it sits on, where its nodes are, whether it is bonding. Gaussians give the numbers.

The same molecule in bigger and bigger sets of Gaussians:

```{code-cell} python
from pyscf import gto, scf

E_two_atoms = -1.0                                    # two hydrogen atoms, in hartree
for basis in ("sto-3g", "6-31g", "cc-pvdz", "cc-pvtz", "cc-pvqz"):
    mol = gto.M(atom="H 0 0 0; H 0 0 0.741", basis=basis, verbose=0)      # distance in angstrom
    E = scf.RHF(mol).run().e_tot
    print(f"{basis:8s} {mol.npgto_nr():3d} Gaussians   bond energy {27.2114 * (E_two_atoms - E):.2f} eV")
```

- **The first line is the picture of this lecture made numerical**: one 1s-like function on each atom, each a fixed sum of three Gaussians.
- **The energy settles** near 3.6 eV: the Hartree-Fock limit of Lecture 7.2. The measured bond energy is 4.75 eV, and the 1.1 eV still missing is correlation, which no basis can supply to one determinant.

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

### Diatomic molecules of the second row

Nothing limits the method to two atomic orbitals. With $N$ basis functions the matrices are $N\times N$ and there are $N$ molecular orbitals, each a mixture of all the atomic orbitals. Two rules from the two-level problem say which mixtures matter:

- **Orbitals mix when they are close in energy.** A 1s orbital of oxygen, 500 eV below everything else, stays as it is. The valence orbitals do the bonding.
- **Orbitals mix when they overlap.** If the overlap vanishes by symmetry, so does the coupling.

#### Sigma and pi

Atoms from lithium to neon bring 2s and 2p orbitals. Take the bond along $z$. Two $p_z$ orbitals point at each other; two $p_x$ orbitals, or two $p_y$, stand side by side.

```{code-cell} python
:tags: [hide-input]
# synced: overlap_types
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Three ways for two atomic orbitals to overlap. Teal and orange are the two signs of the wavefunction. Top: lobes of the same sign meet, and density builds up between the nuclei. Bottom: lobes of opposite sign meet, and a node appears between the nuclei.

- **$\sigma$ orbitals** are round about the bond: s with s, or $p_z$ with $p_z$.
- **$\pi$ orbitals** have a nodal plane that contains the bond: $p_x$ with $p_x$, and equally $p_y$ with $p_y$. They come in degenerate pairs.
- **A $p_x$ and a $p_z$ do not mix at all.** The positive and negative parts of their overlap cancel.
- **Side-by-side overlap is weaker than head-on.** The coupling is smaller, so $\pi$ and $\pi^*$ are split less than $\sigma$ and $\sigma^*$.

#### Filling the levels

```{code-cell} python
:tags: [hide-input]
# synced: diatomic_mo
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The valence molecular orbitals of N$_2$ and O$_2$, with their electrons. Heights are schematic. The order of $\sigma_{2p}$ and $\pi_{2p}$ differs: up to nitrogen the 2s and $2p_z$ orbitals mix, which pushes $\sigma_{2p}$ up.

#### Across the row

```{code-cell} python
:tags: [hide-input]
# synced: diatomic_row
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Top: the valence orbitals of B$_2$ to Ne$_2$ with their electrons, bonding in teal and antibonding in orange. Dotted lines join the same orbital in neighboring molecules; $\sigma_{2p}$ and $\pi_{2p}$ change places between N$_2$ and O$_2$. Heights show the order only. Bottom: measured bond energies and bond lengths.

| | valence electrons | bond order | bond length | bond energy | unpaired |
| :-- | :-: | :-: | :-: | :-: | :-: |
| B$_2$ | 6 | 1 | 159 pm | 3.0 eV | 2 |
| C$_2$ | 8 | 2 | 124 pm | 6.2 eV | 0 |
| N$_2$ | 10 | 3 | 110 pm | 9.8 eV | 0 |
| O$_2$ | 12 | 2 | 121 pm | 5.1 eV | 2 |
| F$_2$ | 14 | 1 | 141 pm | 1.6 eV | 0 |
| Ne$_2$ | 16 | 0 | none | not bound | 0 |

- **Bond order tracks the bond.** From B$_2$ to N$_2$ bonding orbitals fill, and the bond shortens and strengthens. From N$_2$ to Ne$_2$ the antibonding orbitals fill and undo it.
- **The order of the levels can be checked.** B$_2$ is found to have two unpaired electrons and C$_2$ none. That fits only if $\pi_{2p}$ lies below $\sigma_{2p}$ in both.
- **Oxygen is paramagnetic.** Its last two electrons go into the two degenerate $\pi^*$ orbitals, one in each with parallel spins, by Hund's rule ([Lecture 7.1](01-multi-electron-atoms.md)). O$_2$ is a triplet, and liquid oxygen is held between the poles of a magnet. A drawing with all electrons paired, O=O, cannot explain this.

#### Try it: fill the orbitals

:::{anywidget} ../widgets/mo_diagram.mjs
{"molecule": "N2"}
:::

- **Pick a molecule** and the electrons drop in from the bottom, two to an orbital, one in each orbital of a degenerate pair before any pairing.
- **Read the result** under the diagram: bonding and antibonding electrons, the bond order, how many electrons are unpaired, and the measured bond.
- **Change the charge** to remove or add an electron, and watch which orbital it leaves or enters.
- **Click a level** to see that orbital drawn on a plane through the two nuclei. A dashed line to an atomic level is darker when that atomic orbital has a larger share.

The levels are computed, not sketched: extended Hückel theory, the method of the [lab](../demos/16-demo-extended-huckel.md), at each molecule's measured bond length, with one constant adjusted so that $\sigma_{2p}$ and $\pi_{2p}$ change places between N$_2$ and O$_2$, where photoelectron spectra put the switch. Heights keep the order of the levels, not their spacing, and an ion is drawn with the levels of its neutral molecule.

:::{note} **Example: oxygen and its ions**

The bond lengths of O$_2^+$, O$_2$, O$_2^-$ and O$_2^{2-}$ are 112, 121, 135 and 149 pm. Explain the trend.

O$_2$ has bond order 2, with two electrons in $\pi^*$. Each electron added goes into $\pi^*$, an antibonding orbital, and each one removed comes out of it:

| | electrons in $\pi^*$ | bond order | bond length |
| :-- | :-: | :-: | :-: |
| O$_2^+$ | 1 | $2\frac{1}{2}$ | 112 pm |
| O$_2$ | 2 | 2 | 121 pm |
| O$_2^-$ | 3 | $1\frac{1}{2}$ | 135 pm |
| O$_2^{2-}$ | 4 | 1 | 149 pm |

Removing an electron from O$_2$ strengthens the bond, which no picture of shared electron pairs would suggest.
:::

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

#### Carbon monoxide

Hydrogen fluoride showed three things: atomic levels that do not match, orbitals that lean toward the atom with the lower levels, and orbitals with no partner that stay on their atom as lone pairs. Carbon monoxide shows the same three with $\sigma$ and $\pi$ orbitals.

```{code-cell} python
:tags: [hide-input]
# synced: co_mo
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Left: the valence orbitals of CO between the atomic levels of C and O, with its ten valence electrons. A dashed line is darker when that atomic orbital has a larger share. Right: the highest filled orbital and the lowest empty one on a plane through the nuclei; teal and orange are the two signs. Heights show the order only.

- **The same filling as N$_2$.** Ten valence electrons, bond order 3. At 11.1 eV this is the strongest bond of any diatomic molecule.
- **Oxygen's levels are lower**, so the bonding orbitals lean toward oxygen and the antibonding ones toward carbon.
- **The highest filled orbital, $\sigma_{2p}$, has become mostly a lone pair on carbon**, pointing away from oxygen. The count of bond order still books it as bonding, yet removing one of its electrons hardly changes the bond: 112 pm in CO$^+$ against 113 pm in CO.
- **The lone pair balances the lean.** The bonding electrons lean toward oxygen, the lone pair sits on carbon, and the two nearly cancel: the dipole moment of CO is only 0.11 D.
- **The lowest empty orbital, $\pi^*$, is also mostly on carbon.** So carbon is the end that reacts. CO binds to metals through carbon, giving its lone pair and taking electrons back into $\pi^*$. That is how it attaches to the iron of hemoglobin.
- **The order can be checked.** Photoelectron spectra ([Lecture 7.2](02-hartree-fock.md)) find the three highest filled levels of CO at 14.0, 16.9 and 19.7 eV. This model puts them at 14.4, 15.6 and 17.2 eV.

A model this simple has limits. Nothing in it resists piling electrons onto one atom, so it overstates how far a polar bond leans: the widget's bonding orbital of LiF sits wholly on fluorine, while the measured dipole moment is 84% of a full charge moved. The average field of Hartree-Fock supplies the missing repulsion.

### Conjugated molecules: orbitals over many atoms

In a flat molecule with alternating single and double bonds, such as butadiene or benzene, each carbon has one p orbital standing perpendicular to the plane. These overlap sideways with their neighbors and form $\pi$ orbitals over the whole chain. They change sign across the plane of the molecule and the $\sigma$ orbitals do not, so the two kinds do not mix, and the $\pi$ orbitals can be looked at by themselves. Each carbon gives one electron to them.

#### Butadiene: orbitals like waves

Butadiene, H$_2$C=CH-CH=CH$_2$, has four carbons, four p orbitals and so four $\pi$ orbitals. Here they are from a Hartree-Fock calculation, with every atom and every electron included:

```{code-cell} python
:tags: [hide-input]
# synced: pi_butadiene
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The four $\pi$ orbitals of butadiene from Hartree-Fock, seen from above the plane of the molecule; teal and orange are the two signs. The black line is the chain of carbons. The four $\pi$ electrons fill the two lowest.

- **The orbitals are standing waves along the chain**, with 0, 1, 2 and 3 nodes: the particle in a box of [Lecture 3.2](../ch03/02-particle-in-a-box.md) on four points. More nodes, higher energy.
- **Every orbital belongs to the whole molecule.** No pair of electrons sits in one double bond. The lowest orbital is bonding between every pair of neighbors, the middle bond included.
- **Spreading out lowers the energy.** Butadiene is more stable than two separate double bonds would be, and its middle bond is shorter than a single bond: 146 pm against 154 pm in ethane.
- **The energies are in eV**, as in the atoms of Lecture 7.2. Minus the energy of the highest filled orbital, 8.6 eV, estimates the ionization energy; the measured value is 9.1 eV.

#### Benzene

```{code-cell} python
:tags: [hide-input]
# synced: pi_benzene
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The six $\pi$ orbitals of benzene from Hartree-Fock, seen from above the ring. Two maps side by side are a degenerate pair. Six electrons fill the three lowest.

- **The lowest orbital has no node.** The next two have one nodal line each, then two with two, and the highest changes sign at every carbon.
- **The levels come in pairs.** A ring has waves running both ways around, as for the particle on a ring in [Lecture 4.4](../ch04/04-angular-momentum.md).
- **Six electrons exactly fill the three bonding orbitals.** A filled set of this kind is unusually stable: about 150 kJ/mol more than three separate double bonds, measured through heats of hydrogenation. This is what chemists call **aromaticity**.
- **All six bonds are alike.** The filled orbitals put the same density on every carbon and between every pair of neighbors. Benzene does not have three short and three long bonds: all are 140 pm.

#### A model with two numbers

Long before such calculations were possible, Erich Hückel (1931) found these patterns with almost no computing. Keep one p orbital on each carbon, give each the same energy $\alpha$, and couple each to its bonded neighbors with the same number $\beta$, which is negative. The matrix is then a map of which atoms are bonded, and its levels are $\alpha + x\,\beta$: for butadiene $x = \pm1.618$ and $\pm0.618$, for benzene $x = \pm2$ and $\pm1$ twice. How well do two numbers do?

```{code-cell} python
:tags: [hide-input]
# synced: huckel_trend
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The Hartree-Fock energy of every $\pi$ orbital of ethylene, butadiene, hexatriene and benzene against its level in Hückel's model. Dashed: straight lines through the filled and through the empty orbitals.

- **The filled orbitals of four molecules fall on one line**, to within 0.4 eV. Its slope is $\beta = -3.7$ eV.
- **The model has the right nodes, the right order and the right pairs.** It knows only which carbons are bonded.
- **The empty orbitals need their own line.** In Hartree-Fock a filled orbital feels the repulsion of the other $N - 1$ electrons and an empty one that of all $N$, so the empty set is pushed up. Hückel's model has no repulsion at all.
- **A simple model is for understanding, a program for numbers**: the same division of labor as between atomic orbitals and Gaussians.

:::{tip} **Going further: Hückel's model in formulas**
:class: dropdown

The matrix problem $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$ with

$$
H_{ii} = \alpha, \qquad H_{ij} = \begin{cases}\beta & \text{atoms } i \text{ and } j \text{ bonded}\\ 0 & \text{otherwise}\end{cases}, \qquad \mathbf{S} = \mathbf{1}
$$

Ethylene is the two-level problem with equal levels, $E = \alpha \pm \beta$, and its two $\pi$ electrons have $E_\pi = 2\alpha + 2\beta$. For butadiene

$$
\mathbf{H} = \begin{pmatrix}\alpha & \beta & 0 & 0\\ \beta & \alpha & \beta & 0\\ 0 & \beta & \alpha & \beta\\ 0 & 0 & \beta & \alpha\end{pmatrix}
$$

A chain of $N$ carbons has the levels and orbitals of a particle in a box on $N$ points:

$$
E_k = \alpha + 2\beta\cos\frac{k\pi}{N + 1}, \qquad k = 1, \dots, N
$$

$$
c_j^{(k)} \propto \sin\frac{jk\pi}{N + 1}
$$

$$
E_{\text{LUMO}} - E_{\text{HOMO}} = 4\,|\beta|\,\sin\frac{\pi}{2(N + 1)}
$$

- Butadiene: $E_\pi = 4\alpha + 4.472\beta$, against $4\alpha + 4\beta$ for two ethylenes. The difference, $0.472\beta$, is the **delocalization energy**.
- Benzene: levels $\alpha + 2\beta$, $\alpha + \beta$ twice, $\alpha - \beta$ twice, $\alpha - 2\beta$, so $E_\pi = 6\alpha + 8\beta$ and the delocalization energy is $2\beta$.
- The lab on [extended Hückel theory](../demos/16-demo-extended-huckel.md) carries the idea to every valence orbital.
:::

#### The gap and the color

The highest occupied orbital (HOMO) and the lowest unoccupied one (LUMO) are separated by a gap, and the first strong absorption of light lifts an electron across it.

| molecule | double bonds | Hartree-Fock gap | absorbs at |
| :-- | :-: | :-: | :-: |
| ethylene | 1 | 14.8 eV | 165 nm |
| butadiene | 2 | 12.0 eV | 217 nm |
| hexatriene | 3 | 10.5 eV | 258 nm |
| $\beta$-carotene | 11 | | 450 nm |

- **Longer chains absorb at longer wavelengths.** The levels crowd together as the box grows, as in the dye model of [Lecture 3.3](../ch03/02-particle-in-a-box.md).
- **Around ten double bonds the absorption reaches the visible.** Carotene absorbs blue light and looks orange.
- **The trend is right, the numbers are not.** A photon of 217 nm carries 5.7 eV, not 12.0 eV. The energy of an empty Hartree-Fock orbital is that of an added electron, not of an electron lifted from below, which still feels the attraction of the hole it left. The [lab](../demos/13-demo-bonds-and-molecules.md) computes the excited states themselves.

### A bigger molecule: ferrocene

Ferrocene, Fe(C$_5$H$_5$)$_2$, is an iron atom held between two flat rings of five carbons. Its sandwich structure, found in 1952, started the chemistry of metals bonded to carbon rings. It has 21 atoms, 59 valence orbitals and 58 valence electrons. The matrix problem is the one solved all along, with iron's 4s, 4p and 3d orbitals added to the basis.

```{code-cell} python
:tags: [hide-input]
# synced: ferrocene_mo
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Ferrocene by extended Hückel theory. Left: the molecule. Middle: every valence level up to $-5$ eV, and the levels inside the red frame enlarged. Each enlarged bar is colored by what the orbital is made of: orange for iron 3d, teal for the ring $\pi$ orbitals, gray for the rest; thin gray lines are bonds within the rings. Two bars side by side are a degenerate pair. Right: orbitals a, b and c on a plane that contains the axis; the black lines are the rings seen edge on.

- **It looks complicated.** Twenty-nine filled orbitals, each spread over 21 atoms.
- **Most of them are the rings' own bonds.** Twenty of the filled orbitals are the C-C and C-H bonds, and they hardly notice the iron.
- **Eleven orbitals carry the chemistry**, the colored bars: six $\pi$ orbitals of the rings, three filled ones from each, and iron's five 3d orbitals.
- **Symmetry decides what mixes.** A ring $\pi$ orbital with one nodal plane has the shape of $d_{xz}$ or $d_{yz}$. They mix into a bonding pair (a), filled, and an antibonding pair (c), empty. That pair of orbitals is the bond between iron and the rings.
- **The other three d orbitals find little to overlap with** and stay on the iron (b is $d_{z^2}$), filled.
- **Eighteen electrons fill nine of the eleven**, everything below a gap of 3.2 eV. A filled set of this kind is what makes ferrocene so stable. Chemists call it the **18-electron rule**; it does for transition metals what the octet does for carbon.
- **The gap is in the visible.** Ferrocene absorbs blue light, near 440 nm or 2.8 eV, and is orange.

The same picture describes chromium between two benzene rings, Cr(C$_6$H$_6$)$_2$, again with 18 electrons. Hartree-Fock or a better method changes the numbers, not the pattern.

(from-a-curve-to-a-surface)=
### From a curve to a surface: a reaction

Orbitals gave the energy of a molecule for fixed nuclei. Move the nuclei and the energy changes: for a diatomic molecule that was the curve $E(R)$. Take three hydrogen atoms on a line, A, B and C, with distances $r_1$ from A to B and $r_2$ from B to C. The Born-Oppenheimer energy now depends on two distances, $E(r_1, r_2)$: a **potential energy surface**. The simplest of all chemical reactions happens on it:

$$
\text{H}_A + \text{H}_B\text{H}_C \longrightarrow \text{H}_A\text{H}_B + \text{H}_C
$$

```{code-cell} python
:tags: [hide-input]
# synced: h3_surface
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Left: the energy of three hydrogen atoms on a line as a map; light is low. Teal: the floor of the two valleys. Right: the energy along the floor, with the arrangement of the atoms at the start, at the saddle and at the end.

- **Two valleys.** At large $r_1$ atom A is far away and the map shows the curve of the molecule BC across the valley. At large $r_2$ the molecule is AB.
- **A pass between them.** The lowest way from one valley to the other climbs to a **saddle**, where the three atoms are evenly spaced, 1.76 $a_0$ apart. This arrangement is the **transition state**, and its height, 0.44 eV here, is the barrier of the reaction. The best calculations today give 0.42 eV [@mielke2003].
- **One bond forms as the other breaks.** The barrier is a tenth of the 4.75 eV it would cost to break H$_2$ first.
- **This map is 95 years old.** Henry Eyring and Michael Polanyi drew the first one in 1931 [@eyring1931], from a formula of Fritz London that builds the energy of three atoms out of the curves of the three pairs. The surface drawn here is theirs with a correction by Sato [@sato1955].

#### Watching the atoms move

On the surface the nuclei move as Newton's equations say, with the force given by the slope. In 1965 Martin Karplus, Richard Porter and R. D. Sharma followed thousands of such collisions on a computer, on a surface that Porter and Karplus had computed [@porter1964; @karplus1965]. Here are two, with the molecule BC vibrating with its zero-point energy at the start:

```{code-cell} python
:tags: [hide-input]
# synced: h3_reaction
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.close(fig)
HTML(ani.to_jshtml())
```

Fig. Two collisions of H with H$_2$ on the same surface. Left: the paths on the map. Right: the three atoms; a line joins two atoms closer than 2.1 $a_0$. Purple: atom A arrives with 0.20 eV. Orange: with 0.50 eV.

- **The wiggle is the vibration** of the molecule as the atom approaches.
- **At 0.20 eV the atom turns back.** The path climbs toward the saddle, stops, and returns down the same valley: no reaction.
- **At 0.50 eV it crosses.** B lets go of C and leaves with A. The path comes out of the other valley wiggling: the new molecule vibrates, and C flies off.
- **It is over in 50 femtoseconds**, a few vibrations of the molecule.
- **The energy must be in the right motion.** With its zero-point energy of 0.27 eV, the slow collision had 0.47 eV in all, more than the barrier, and still failed. Vibration across the valley does not push along it.
- **Electrons by quantum mechanics, nuclei by Newton.** That division is good for a first picture. A full treatment makes the nuclei quantum too, and then light atoms such as hydrogen also tunnel through the barrier ([Lecture 3.4](../ch03/03-tunneling.md)).

Counting how many collisions react at each energy and temperature gives the rate constant of the reaction: chemical kinetics from the Schrödinger equation. The labs below do it.

### Simple pictures and programs

| | basis | matrix elements | electron repulsion |
| :-- | :-- | :-- | :-- |
| atomic orbitals, by hand | one or two orbitals on each atom | a few integrals | left out, or one electron |
| Hückel's model | one p orbital on each carbon | two numbers, $\alpha$ and $\beta$, fitted | left out |
| extended Hückel | every valence orbital | atomic levels and computed overlaps | left out |
| Hartree-Fock ([7.2](02-hartree-fock.md)) | many Gaussians on every atom | computed integrals | average field, by iteration |
| beyond | the same | the same | correlation added |

The patterns of this lecture survive the better calculation: bonding and antibonding, the count of nodes, the pairs of degenerate levels in a ring, the gap that shrinks with length. The numbers come from the programs. Both rest on one equation, $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$, and one principle, two electrons to an orbital.

:::{seealso} Computational labs
- **Bonds.** [The hydrogen molecule ion](../demos/12-demo-h2plus.md) computes the curves of H$_2^+$. [From a Bond to a Molecule](../demos/13-demo-bonds-and-molecules.md) pulls H$_2$ apart with one determinant and with all of them, computes O$_2$ and its ions, the absorption of polyenes and the orbitals of benzene. [The Heitler-London Bond](../demos/17-demo-heitler-london.md) recreates the 1927 calculation of H$_2$.
- **Orbitals.** [Extended Hückel Theory](../demos/16-demo-extended-huckel.md) writes Hoffmann's method for all valence electrons in fifteen lines, and [The Woodward-Hoffmann Rules](../demos/20-demo-woodward-hoffmann.md) uses it to follow orbitals through a ring closure. In [A Molecular Playground](../demos/21-demo-molecular-playground.md) you type any small organic molecule and get its structure, orbitals, charges and infrared spectrum; [QM/MM, a Molecule in Water](../demos/22-demo-qmmm.md) puts a quantum molecule among classical water molecules.
- **Reactions.** [The Reaction H + H$_2$](../demos/15-demo-h-plus-h2.md) computes the surface from scratch, runs the collisions and finds the rate constant. [The First Potential Energy Surface](../demos/19-demo-leps-surface.md) rebuilds the surface of Eyring and Polanyi and uses it for F + H$_2$.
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

#### Problem 6: Fluorine and neon

Use the widget above to check your answers. (a) Fill the molecular orbitals for F$_2$ and explain why its bond is so much weaker than that of N$_2$. (b) Which of F$_2^+$ and F$_2^-$ has the stronger bond? (c) Ne$_2$ is not bound, but Ne$_2^+$ is. Explain.

#### Problem 7: Isoelectronic molecules

(a) CO and CN$^-$ have the same number of valence electrons as N$_2$. What bond order do they have? (b) NO has one electron more. In which orbital is it, what is the bond order, and is NO magnetic? (c) Predict whether NO$^+$ has a shorter or longer bond than NO.

:::{admonition} **Solution**
:class: dropdown solution

(a) Ten valence electrons fill the same orbitals as in N$_2$: bond order 3. Both have very strong, short bonds; CO, at 11.1 eV, has the strongest bond of any diatomic molecule. The orbitals are no longer shared equally: they lean toward the atom of lower energy, as in the polar bond of HF.

(b) The eleventh electron goes into a $\pi^*$ orbital. Bond order $(8 - 3)/2 = 2\frac{1}{2}$. With one unpaired electron NO is a radical and is paramagnetic.

(c) Removing the $\pi^*$ electron raises the bond order to 3: NO$^+$ has the shorter bond, 106 pm against 115 pm. As with O$_2^+$, ionization strengthens the bond.
:::

#### Problem 8: A polar bond in numbers

Model the bond of HF as a two-level problem with orthogonal orbitals: $\alpha_{\text{H}} = -13.6$ eV, $\alpha_{\text{F}} = -17.4$ eV and a coupling of $-3.0$ eV. (a) Find the energies of the bonding and antibonding orbitals from the formula of Lecture 6.1. (b) The bonding orbital is $\cos\theta\,f_{\text{F}} + \sin\theta\,f_{\text{H}}$ with $\tan2\theta = 2|v|/\Delta E$. Find the fraction of each of its electrons on fluorine. (c) With two electrons in it, what net charge does this leave on hydrogen? (d) Repeat with the gap doubled. Which way does the bond go?
