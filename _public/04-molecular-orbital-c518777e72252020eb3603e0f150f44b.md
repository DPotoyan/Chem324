---
kernelspec:
  name: python3
  display_name: Python 3
---

# Molecular Orbitals

:::{note} **What you need to know**

- A molecule with $N$ basis functions has $N$ molecular orbitals, found from the same matrix problem as before. Orbitals mix strongly when they are close in energy and overlap well.
- Two p orbitals can overlap head-on, giving $\sigma$ orbitals, or side by side, giving $\pi$ orbitals. Filling the resulting levels explains the bonds of N$_2$, O$_2$ and F$_2$, and why O$_2$ is a magnet.
- In a flat conjugated molecule the $\pi$ electrons can be treated alone. **Hückel theory** keeps one p orbital on each carbon, one energy $\alpha$ for each, and one coupling $\beta$ between bonded neighbors. The matrix is then a map of which atoms are bonded.
- The $\pi$ orbitals spread over the whole molecule and look like the waves of a particle in a box. Spreading out lowers the energy: the **delocalization energy**, which is largest for benzene.
- The gap between the highest filled and the lowest empty orbital sets the color of a conjugated molecule, and shrinks as the chain grows.

:::

### From two orbitals to many

[Lecture 7.3](03-chemical-bond.md) built bonds from two atomic orbitals at a time. Nothing limits the linear variational method to two. With $N$ basis functions the matrices are $N\times N$ and there are $N$ molecular orbitals, each a mixture of all the atomic orbitals. Two rules from the two-level problem say which mixtures matter:

- **Orbitals mix when they are close in energy.** A 1s orbital of oxygen, 500 eV below everything else, stays as it is. The valence orbitals do the bonding.
- **Orbitals mix when they overlap.** If the overlap vanishes by symmetry, so does the coupling.

### Diatomic molecules of the second row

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

| | valence electrons | bond order | bond length | bond energy | unpaired |
| :-- | :-: | :-: | :-: | :-: | :-: |
| B$_2$ | 6 | 1 | 159 pm | 3.0 eV | 2 |
| C$_2$ | 8 | 2 | 124 pm | 6.2 eV | 0 |
| N$_2$ | 10 | 3 | 110 pm | 9.8 eV | 0 |
| O$_2$ | 12 | 2 | 121 pm | 5.1 eV | 2 |
| F$_2$ | 14 | 1 | 141 pm | 1.6 eV | 0 |
| Ne$_2$ | 16 | 0 | none | not bound | 0 |

- **Bond order tracks the bond.** From B$_2$ to N$_2$ bonding orbitals fill, and the bond shortens and strengthens. From N$_2$ to Ne$_2$ the antibonding orbitals fill and undo it.
- **Oxygen is paramagnetic.** Its last two electrons go into the two degenerate $\pi^*$ orbitals, one in each with parallel spins, by Hund's rule ([Lecture 7.1](01-multi-electron-atoms.md)). O$_2$ is a triplet, and liquid oxygen is held between the poles of a magnet. A drawing with all electrons paired, O=O, cannot explain this.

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

### Conjugated molecules: Hückel theory

#### Three simplifications

In a flat molecule with alternating single and double bonds, such as butadiene or benzene, each carbon has one p orbital standing perpendicular to the plane. These overlap sideways with their neighbors and form $\pi$ orbitals over the whole chain. They do not mix with the $\sigma$ orbitals in the plane, so the $\pi$ electrons can be treated by themselves, one from each carbon.

Erich Hückel (1931) reduced the matrix problem $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$ to almost nothing:

:::{important} **Hückel theory**

$$
H_{ii} = \alpha, \qquad H_{ij} = \begin{cases}\beta & \text{atoms } i \text{ and } j \text{ bonded}\\ 0 & \text{otherwise}\end{cases}, \qquad \mathbf{S} = \mathbf{1}
$$

- Basis: one p orbital on each carbon
- $\alpha$: the energy of an electron in one such orbital
- $\beta$: the coupling between neighbors, **negative**
- The matrix is a map of the molecule, and its eigenvalues are $E = \alpha + x\,\beta$
:::

Ethylene, with two carbons, is the two-level problem with equal levels:

$$
\mathbf{H} = \begin{pmatrix}\alpha & \beta\\ \beta & \alpha\end{pmatrix}, \qquad E = \alpha \pm \beta
$$

Its two $\pi$ electrons fill the lower level: $E_\pi = 2\alpha + 2\beta$. This is the $\pi$ bond of a double bond, and the unit against which larger molecules are measured.

#### Butadiene: orbitals like waves

Butadiene has four carbons in a row, each bonded to the next:

$$
\mathbf{H} = \begin{pmatrix}\alpha & \beta & 0 & 0\\ \beta & \alpha & \beta & 0\\ 0 & \beta & \alpha & \beta\\ 0 & 0 & \beta & \alpha\end{pmatrix}
$$

```{code-cell} python
:tags: [hide-input]
# synced: huckel_butadiene
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The four $\pi$ orbitals of butadiene. Each circle sits on a carbon; its size is the weight of that carbon's p orbital and its color the sign. The four $\pi$ electrons fill the two lowest.

- **The orbitals are standing waves along the chain**, with 0, 1, 2 and 3 nodes: the particle in a box of [Lecture 3.2](../ch03/02-particle-in-a-box.md) on four points. More nodes, higher energy.
- **Every orbital belongs to the whole molecule.** No pair of electrons sits in one double bond.
- **Spreading out lowers the energy.** The four electrons have $E_\pi = 2(\alpha + 1.618\beta) + 2(\alpha + 0.618\beta) = 4\alpha + 4.472\beta$. Two separate ethylene double bonds would have $4\alpha + 4\beta$. The difference, $0.472\beta$, is the **delocalization energy**.

The matrix is the same for every molecule except for the positions of the $\beta$s, so one short function handles them all:

```{code-cell} python
import numpy as np

def huckel(bonds, n):
    A = np.zeros((n, n))
    for i, j in bonds:
        A[i, j] = A[j, i] = 1                # one beta for each pair of bonded carbons
    return np.linalg.eigvalsh(A)[::-1]       # E = alpha + x beta; beta < 0, so the largest x is lowest

molecules = {"ethylene": ([(0, 1)], 2),
             "butadiene": ([(0, 1), (1, 2), (2, 3)], 4),
             "benzene": ([(i, (i + 1) % 6) for i in range(6)], 6)}

for name, (bonds, n) in molecules.items():
    x = huckel(bonds, n)
    E_pi = 2 * x[: n // 2].sum()             # two electrons in each of the lowest n/2 orbitals
    print(f"{name:10s} x = {np.round(x, 3)}")
    print(f"           pi energy {n} alpha + {E_pi:.3f} beta     delocalization {E_pi - n:.3f} beta")
```

#### Benzene

```{code-cell} python
:tags: [hide-input]
# synced: huckel_benzene
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The six $\pi$ orbitals of benzene and their levels. The lowest has no node; the next two, degenerate, have one nodal line each; then two with two; the highest changes sign at every carbon.

- **The levels are $\alpha + 2\beta$, $\alpha + \beta$ twice, $\alpha - \beta$ twice, $\alpha - 2\beta$.** A ring has waves running both ways around, so its levels come in pairs, like those of the particle on a ring in [Lecture 4.4](../ch04/04-angular-momentum.md).
- **Six electrons exactly fill the three bonding orbitals.** $E_\pi = 6\alpha + 8\beta$, against $6\alpha + 6\beta$ for three ethylene double bonds.
- **The delocalization energy is $2\beta$**, four times that of butadiene and the largest for any ring of this size. Measured through heats of hydrogenation it is about 150 kJ/mol, which makes $\beta \approx -75$ kJ/mol. This extra stability is what chemists call **aromaticity**.
- **All six bonds are alike.** The filled orbitals put the same density on every carbon and between every pair of neighbors. Benzene does not have three short and three long bonds.

#### The gap and the color

The highest occupied orbital (HOMO) and the lowest unoccupied one (LUMO) are separated by a gap, and the first strong absorption of light lifts an electron across it. For a chain of $N$ carbons Hückel theory gives

$$
E_{\text{LUMO}} - E_{\text{HOMO}} = 4\,|\beta|\,\sin\frac{\pi}{2(N + 1)}
$$

| molecule | carbons | gap | absorbs at |
| :-- | :-: | :-: | :-: |
| ethylene | 2 | $2.00\,\vert\beta\vert$ | 165 nm |
| butadiene | 4 | $1.24\,\vert\beta\vert$ | 217 nm |
| hexatriene | 6 | $0.89\,\vert\beta\vert$ | 258 nm |
| $\beta$-carotene | 22 | $0.27\,\vert\beta\vert$ | 450 nm |

- **Longer chains absorb at longer wavelengths.** The levels crowd together as the box grows, as in the dye model of [Lecture 3.3](../ch03/02-particle-in-a-box.md).
- **Around ten double bonds the absorption reaches the visible.** Carotene absorbs blue light and looks orange.
- **The trend is right, the numbers are not.** One value of $\beta$ cannot fit all four molecules. Hückel theory leaves out the repulsion between the electrons altogether.

### What the simple theories give, and what programs add

| | basis | matrix elements | electron repulsion |
| :-- | :-- | :-- | :-- |
| Hückel theory | one p orbital on each carbon | two numbers, $\alpha$ and $\beta$, fitted | left out |
| Hartree-Fock ([7.2](02-hartree-fock.md)) | many Gaussians on every atom | computed integrals | average field, by iteration |
| beyond | the same | the same | correlation added |

The patterns of this lecture survive the better calculation: the count of nodes, the pairs of degenerate levels in a ring, the gap that shrinks with length. The numbers come from the programs. Both rest on one equation, $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$, and one principle, two electrons to an orbital.

:::{seealso} Computational lab
[From a Bond to a Molecule](../demos/13-demo-bonds-and-molecules.md) computes O$_2$ and its ions, the absorption of polyenes and the orbitals of benzene by Hartree-Fock in a Colab notebook. [Extended Hückel Theory](../demos/16-demo-extended-huckel.md) writes Hoffmann's method for all valence electrons in fifteen lines: the barrier of ethane, the bend of water, and the $\pi$ orbitals of benzene without assuming them. [The Woodward-Hoffmann Rules](../demos/20-demo-woodward-hoffmann.md) uses it to follow orbitals through a ring closure and find which way the ends must turn. In [A Molecular Playground](../demos/21-demo-molecular-playground.md) you type any small organic molecule and get its structure, orbitals, charges and infrared spectrum, and [QM/MM, a Molecule in Water](../demos/22-demo-qmmm.md) puts a quantum molecule among classical water molecules.
:::

### Problems

#### Problem 1: Isoelectronic molecules

(a) CO and CN$^-$ have the same number of valence electrons as N$_2$. What bond order do they have? (b) NO has one electron more. In which orbital is it, what is the bond order, and is NO magnetic? (c) Predict whether NO$^+$ has a shorter or longer bond than NO.

:::{admonition} **Solution**
:class: dropdown solution

(a) Ten valence electrons fill the same orbitals as in N$_2$: bond order 3. Both have very strong, short bonds; CO, at 11.1 eV, has the strongest bond of any diatomic molecule. The orbitals are no longer shared equally: they lean toward the atom of lower energy, as in the polar bond of Lecture 7.3.

(b) The eleventh electron goes into a $\pi^*$ orbital. Bond order $(8 - 3)/2 = 2\frac{1}{2}$. With one unpaired electron NO is a radical and is paramagnetic.

(c) Removing the $\pi^*$ electron raises the bond order to 3: NO$^+$ has the shorter bond, 106 pm against 115 pm. As with O$_2^+$, ionization strengthens the bond.
:::

#### Problem 2: Fluorine and neon

(a) Fill the molecular orbitals for F$_2$ and explain why its bond is so much weaker than that of N$_2$. (b) Which of F$_2^+$ and F$_2^-$ has the stronger bond? (c) Ne$_2$ is not bound, but Ne$_2^+$ is. Explain.

#### Problem 3: The allyl system by hand

Allyl has three carbons in a row. (a) Write its Hückel matrix. (b) Setting $x = (E - \alpha)/\beta$, the secular determinant gives $x^3 - 2x = 0$. Find the three levels. (c) The allyl cation has two $\pi$ electrons and the radical three. Find $E_\pi$ and the delocalization energy of each, compared with one ethylene double bond and a lone p orbital of energy $\alpha$.

:::{admonition} **Solution**
:class: dropdown solution

(a) Carbon 2 is bonded to 1 and to 3; carbons 1 and 3 are not bonded to each other:

$$
\mathbf{H} = \begin{pmatrix}\alpha & \beta & 0\\ \beta & \alpha & \beta\\ 0 & \beta & \alpha\end{pmatrix}
$$

(b) $x(x^2 - 2) = 0$ gives $x = \sqrt{2},\ 0,\ -\sqrt{2}$, so the levels are $\alpha + 1.414\beta$, $\alpha$ and $\alpha - 1.414\beta$: one bonding orbital, one **nonbonding** orbital at the energy of an isolated p orbital, and one antibonding orbital.

(c) Cation: two electrons in the lowest orbital, $E_\pi = 2\alpha + 2.828\beta$. A localized picture, one double bond and an empty p orbital, has $2\alpha + 2\beta$. Delocalization energy: $0.828\beta$.

Radical: the third electron goes into the nonbonding orbital and adds $\alpha$: $E_\pi = 3\alpha + 2.828\beta$, against $3\alpha + 2\beta$. The delocalization energy is again $0.828\beta$, nearly twice that of butadiene. This is why allyl cations and radicals form so easily in organic reactions.
:::

#### Problem 4: Cyclobutadiene

Use the `huckel` function for a ring of four carbons. (a) Find the levels and place four $\pi$ electrons in them, following Hund's rule. (b) Compute the delocalization energy relative to two ethylene double bonds. (c) Compare with benzene. What does Hückel theory say about a square ring of four?

#### Problem 5: Why benzene has equal bonds

The **bond order** between neighbors $i$ and $j$ in Hückel theory is the sum over filled orbitals of $2\,c_i\,c_j$. For benzene the filled orbitals have the coefficients $\frac{1}{\sqrt{6}}(1, 1, 1, 1, 1, 1)$, $\frac{1}{\sqrt{12}}(2, 1, -1, -2, -1, 1)$ and $\frac{1}{2}(0, 1, 1, 0, -1, -1)$. (a) Compute the $\pi$ bond order between carbons 1 and 2, and between carbons 2 and 3. (b) Compare with ethylene, where it is 1.

:::{admonition} **Solution**
:class: dropdown solution

(a) Between carbons 1 and 2, adding the three filled orbitals:

$$
2\left[\tfrac{1}{6}(1)(1) + \tfrac{1}{12}(2)(1) + \tfrac{1}{4}(0)(1)\right] = 2\left[\tfrac{1}{6} + \tfrac{1}{6} + 0\right] = \tfrac{2}{3}
$$

Between carbons 2 and 3:

$$
2\left[\tfrac{1}{6}(1)(1) + \tfrac{1}{12}(1)(-1) + \tfrac{1}{4}(1)(1)\right] = 2\left[\tfrac{1}{6} - \tfrac{1}{12} + \tfrac{1}{4}\right] = \tfrac{2}{3}
$$

The two degenerate orbitals contribute differently to the two bonds, but their sum is the same.

(b) Every carbon-carbon bond of benzene has a $\pi$ bond order of $\frac{2}{3}$, between a single bond (0) and a double bond (1). All six bonds have the same length, 140 pm, between the 154 pm of ethane and the 134 pm of ethylene.
:::

#### Problem 6: The gap of a growing chain

Use the `huckel` function for chains of $N = 2, 4, 6, \dots, 20$ carbons. (a) Compute the HOMO-LUMO gap in units of $|\beta|$ for each and check it against the formula. (b) Using butadiene's absorption at 217 nm to fix $\beta$, predict where a chain of 22 carbons absorbs, and compare with $\beta$-carotene. (c) In the particle-in-a-box model of Lecture 3.3 the gap also shrinks with the length of the chain. Compare how the two models depend on $N$ for large $N$.
