---
kernelspec:
  name: python3
  display_name: Python 3
---

# Many-Electron Atoms

:::{note} **What you need to know**

- An atom with more than one electron has no exact solution, because the repulsion $1/r_{12}$ ties the electrons together. Three ideas replace it: give each electron its own **orbital**, make the wavefunction **antisymmetric**, and let each electron feel the **average field** of the others.
- **Electrons are identical.** Exchanging two of them can only multiply the wavefunction by $+1$ or $-1$. For electrons it is always $-1$, space and spin together: the **Pauli principle**. A **Slater determinant** builds such a wavefunction from orbitals, and it vanishes if two electrons are put in the same spin orbital.
- Two electrons in two different orbitals form one **singlet** ($S = 0$, space part symmetric) and three **triplet** states ($S = 1$, space part antisymmetric). In the triplet the electrons stay apart, so it lies lower, by twice the **exchange integral** $K$.
- **Shielding and penetration.** An outer electron sees the nucleus through the inner shells. An s orbital reaches inside them and feels more charge than a p or d orbital of the same shell, so the order is $ns < np < nd$. With two electrons per orbital, this builds the periodic table.
- A configuration with an open shell holds several states, sorted into **terms** $^{2S+1}L_J$. **Hund's rules** pick the lowest: largest $S$, then largest $L$.

:::

### From one electron to many

The hydrogen atom was solved exactly in [Chapter 5](../ch05/01-hydrogenlike-atoms.md). Add a second electron and the exact solution is gone ([Lecture 6.1](../ch06/01-variational-method.md)). In atomic units the Hamiltonian of an atom with $N$ electrons is

$$
\hat{H} = \sum_{i=1}^{N}\left(-\frac{1}{2}\nabla_i^2 - \frac{Z}{r_i}\right) + \sum_{i<j}\frac{1}{r_{ij}}
$$

- **The first sum is solved.** Each term is a hydrogenlike Hamiltonian for one electron. A Hamiltonian that is a sum of independent parts separates: the energies add and the wavefunctions multiply.
- **The second sum spoils it.** The distance $r_{ij}$ between two electrons contains the coordinates of both, so no electron can be treated alone.

```{code-cell} python
:tags: [hide-input]
# synced: many_electron_roadmap
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The plan of the chapter. Three ideas stand in for the exact solution, and the same three ideas serve for atoms and for molecules.

| idea | what it says | where it comes from |
| :-- | :-- | :-- |
| orbitals | each electron has its own one-electron wavefunction | the product that solves the problem without repulsion |
| Pauli principle | the wavefunction changes sign when two electrons are exchanged | a new postulate, about identical particles |
| average field | each electron moves in the smeared-out charge of the others | the variational method of Lecture 6.1 |

This lecture covers the first two and sees the third at work in lithium. [Lecture 7.2](02-hartree-fock.md) turns the third into a method.

### The orbital approximation

Lecture 6.1 treated helium by writing its wavefunction as a product of two 1s orbitals and adjusting their charge. The same step for any atom:

:::{important} **The orbital approximation**

$$
\Psi(1, 2, \dots, N) \approx \phi_a(1)\,\phi_b(2)\cdots\phi_k(N)
$$

- $(1)$ stands for the coordinates of electron 1
- Each $\phi$ is an **orbital**, a wavefunction of one electron
- The list of occupied orbitals is the **configuration**: $1s^2$ for helium, $1s^2\,2s$ for lithium
:::

- **The orbitals are not hydrogen's.** They have the same angular parts $Y_l^m$, since the atom is still round, but their radial parts are adjusted to the other electrons. In helium the best 1s orbital has the charge $\zeta = 27/16$ in place of 2: each electron partly **screens** the nucleus from the other.
- **It is an approximation.** With $\zeta = 27/16$ helium comes out at $-77.5$ eV against the measured $-79.0$ eV. A product says the electrons move independently; in truth they avoid each other, which is called **correlation**.
- **Something is still wrong with the product**, and no choice of orbitals can mend it: it says which electron is in which orbital.

### Electrons are identical

#### Exchange can only change the sign

No experiment can tell one electron from another. Whatever the wavefunction is, the probability must be the same when the labels 1 and 2 are exchanged:

$$
|\Psi(2, 1)|^2 = |\Psi(1, 2)|^2 \quad\Longrightarrow\quad \Psi(2, 1) = \pm\,\Psi(1, 2)
$$

Exchanging twice must give back the original function, which leaves only these two factors. A wavefunction with the plus sign is **symmetric** under exchange, one with the minus sign **antisymmetric**.

A product of two different orbitals, $a(1)\,b(2)$, is neither. It claims that electron 1 is the one in orbital $a$. Two combinations treat the electrons alike:

$$
\Psi_\pm(1, 2) = \frac{1}{\sqrt{2}}\left[a(1)\,b(2) \pm b(1)\,a(2)\right]
$$

#### Where the two particles are

Take two particles in a box of length $L$, with $a$ and $b$ the box states $n = 1$ and $n = 2$. A wavefunction of two particles is a function of two positions, so its density is a map on the plane of $x_1$ and $x_2$:

```{code-cell} python
:tags: [hide-input]
# synced: exchange_maps
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The probability density of two particles in a box, one in state $n = 1$ and one in $n = 2$, on the plane of their positions. On the dashed diagonal the two are at the same place. Gray: the plain product. Purple: the symmetric combination. Orange: the antisymmetric combination.

- **The product is lopsided.** Reflecting the map in the diagonal exchanges $x_1$ and $x_2$, and the gray map changes: particle 1 is spread over the box and particle 2 has a node in the middle.
- **Both combinations are symmetric maps.** Their densities are unchanged by the reflection, as identical particles require.
- **The symmetric combination piles up on the diagonal.** The particles are likely to be found together.
- **The antisymmetric combination vanishes on the diagonal.** At $x_1 = x_2 = x$ it is $a(x)\,b(x) - b(x)\,a(x) = 0$. The two particles are never at the same place. This empty strip is the **Fermi hole**.

The difference can be put in numbers:

```{code-cell} python
import numpy as np

x = np.linspace(0, 1, 801); dx = x[1] - x[0]      # two particles in a box of length 1
a = np.sqrt(2) * np.sin(np.pi * x)                 # box state n = 1
b = np.sqrt(2) * np.sin(2 * np.pi * x)             # box state n = 2
ab = np.outer(a, b)                                # a(x1) b(x2) on the (x1, x2) grid
apart = np.abs(x[:, None] - x[None, :])            # |x1 - x2| at every grid point

states = {"product": ab,
          "symmetric": (ab + ab.T) / np.sqrt(2),
          "antisymmetric": (ab - ab.T) / np.sqrt(2)}
for name, psi in states.items():
    rho = psi**2 * dx * dx                         # probability of each pair (x1, x2)
    rms = np.sqrt((rho * apart**2).sum())          # typical distance between the two
    near = rho[apart < 0.1].sum()                  # chance of finding them within 0.1 L
    print(f"{name:14s} rms distance {rms:.3f} L    within 0.1 L: {100 * near:4.1f}%")
```

```{code-cell} python
:tags: [hide-input]
# synced: fermi_hole
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The distribution of the separation $x_1 - x_2$ for the same three wavefunctions. The antisymmetric combination has zero probability at zero separation.

- **No force is involved.** The two particles in this box do not interact at all. They are kept apart, or drawn together, by the symmetry of the wavefunction alone.
- **For charged particles it matters for the energy.** Electrons that stay apart repel each other less. This is where the rest of the lecture gets its energies.

### The Pauli principle

#### The sign is fixed by nature

Which of the two signs applies is not a choice. It depends only on the kind of particle, and for electrons it is minus. This cannot be derived from the postulates of [Chapter 3](../ch03/07-time-dependence.md); it is one more.

:::{important} **The Pauli principle**

$$
\Psi(2, 1) = -\,\Psi(1, 2)
$$

- The wavefunction of electrons **changes sign** when the coordinates of any two of them are exchanged
- "Coordinates" means **position and spin** together
- Particles of half-integer spin (electrons, protons, neutrons) obey it and are called **fermions**. Particles of integer spin, such as photons, take the plus sign and are called **bosons**
:::

#### Spin orbitals, and the ground state of helium

An electron has a position and a spin, so its one-electron function is an orbital times a spin function, $\alpha$ or $\beta$ ([Lecture 5.3](../ch05/03-spin.md)). The product is a **spin orbital**, such as $1s(1)\,\alpha(1)$. Every orbital gives two spin orbitals.

In the ground state of helium both electrons are in the 1s orbital. The space part, $1s(1)\,1s(2)$, is symmetric, and nothing can be done about that. The minus sign must then come from the spins:

$$
\Psi_{\text{He}} = 1s(1)\,1s(2)\times\frac{1}{\sqrt{2}}\left[\alpha(1)\,\beta(2) - \beta(1)\,\alpha(2)\right]
$$

:::{note} **Example: check the sign**

Exchange the labels 1 and 2 in the helium ground state and compare.

The space part becomes $1s(2)\,1s(1)$, the same product. The spin part becomes

$$
\alpha(2)\,\beta(1) - \beta(2)\,\alpha(1) = -\left[\alpha(1)\,\beta(2) - \beta(1)\,\alpha(2)\right]
$$

Symmetric times antisymmetric is antisymmetric: $\Psi(2, 1) = -\Psi(1, 2)$.
:::

- **Two electrons in one orbital must have opposite spins.** Both spins up, $\alpha(1)\,\alpha(2)$, is symmetric, and with the symmetric space part the total would be symmetric: not allowed.
- **A third electron cannot join them.** There are only two spin functions, so an orbital holds at most two electrons.
- **The exclusion principle.** No two electrons can be in the same spin orbital. For an atom: no two electrons share all four quantum numbers $n$, $l$, $m_l$, $m_s$. This is a consequence of the antisymmetry, and the form in which chemists use it.

### Slater determinants

The helium ground state is a determinant:

$$
\Psi_{\text{He}} = \frac{1}{\sqrt{2}}
\begin{vmatrix}
1s(1)\,\alpha(1) & 1s(1)\,\beta(1)\\
1s(2)\,\alpha(2) & 1s(2)\,\beta(2)
\end{vmatrix}
$$

Multiplying it out gives $1s(1)\alpha(1)\,1s(2)\beta(2) - 1s(1)\beta(1)\,1s(2)\alpha(2)$, the expression above. The same construction works for any number of electrons.

:::{important} **The Slater determinant**

$$
\Psi(1, 2, \dots, N) = \frac{1}{\sqrt{N!}}
\begin{vmatrix}
\chi_1(1) & \chi_2(1) & \cdots & \chi_N(1)\\
\chi_1(2) & \chi_2(2) & \cdots & \chi_N(2)\\
\vdots & \vdots & & \vdots\\
\chi_1(N) & \chi_2(N) & \cdots & \chi_N(N)
\end{vmatrix}
$$

- One **column** for each spin orbital $\chi$, one **row** for each electron
- Exchanging two electrons exchanges two rows, and a determinant then **changes sign**
- Two electrons in the same spin orbital make two columns equal, and the determinant is **zero**
:::

- **It is the orbital approximation, made antisymmetric.** A determinant is a sum of products of the orbitals, each electron taking every orbital in turn, with alternating signs. A configuration still names the occupied orbitals; the determinant no longer says which electron is in which.
- **Both Pauli statements are properties of determinants.** The sign change and the exclusion principle need no further work.

:::{note} **Example: why lithium needs a 2s orbital**

Try to put all three electrons of lithium in the 1s orbital. There are only two 1s spin orbitals, so one must be used twice:

$$
\frac{1}{\sqrt{6}}
\begin{vmatrix}
1s(1)\alpha(1) & 1s(1)\beta(1) & 1s(1)\alpha(1)\\
1s(2)\alpha(2) & 1s(2)\beta(2) & 1s(2)\alpha(2)\\
1s(3)\alpha(3) & 1s(3)\beta(3) & 1s(3)\alpha(3)
\end{vmatrix} = 0
$$

The first and third columns are equal. No such state exists. The third electron must take the next orbital, and the ground state is $1s^2\,2s$:

$$
\Psi_{\text{Li}} = \frac{1}{\sqrt{6}}
\begin{vmatrix}
1s(1)\alpha(1) & 1s(1)\beta(1) & 2s(1)\alpha(1)\\
1s(2)\alpha(2) & 1s(2)\beta(2) & 2s(2)\alpha(2)\\
1s(3)\alpha(3) & 1s(3)\beta(3) & 2s(3)\alpha(3)
\end{vmatrix}
$$

With $2s\,\beta$ in the last column the energy is the same: the ground state of lithium is a pair of states, a doublet.
:::

### Two electrons, two orbitals: singlet and triplet

#### Four states from one configuration

Excite helium to the configuration $1s\,2s$. The two electrons are now in different orbitals, so the space part can be symmetric or antisymmetric, and the spin part must supply the opposite symmetry:

| space part | spin part | total spin | states | name |
| :-- | :-- | :-: | :-: | :-- |
| $\frac{1}{\sqrt{2}}[1s(1)2s(2) + 2s(1)1s(2)]$ | $\frac{1}{\sqrt{2}}[\alpha(1)\beta(2) - \beta(1)\alpha(2)]$ | $S = 0$ | 1 | **singlet** |
| $\frac{1}{\sqrt{2}}[1s(1)2s(2) - 2s(1)1s(2)]$ | $\alpha(1)\alpha(2)$ | $S = 1$ | 3 | **triplet** |
| | $\frac{1}{\sqrt{2}}[\alpha(1)\beta(2) + \beta(1)\alpha(2)]$ | | | |
| | $\beta(1)\beta(2)$ | | | |

- **Two spins of $\frac{1}{2}$ add to a total spin $S = 1$ or $S = 0$**, by the rule of Lecture 5.3 for adding angular momenta. $S = 1$ has three orientations, $M_S = +1, 0, -1$, and its three spin functions are symmetric. $S = 0$ has one, and its spin function is antisymmetric.
- **The number of orientations, $2S + 1$, is the multiplicity**: 1 for a singlet, 3 for a triplet, and 2 for the doublet of lithium.

#### The triplet lies lower

Without the repulsion the four states would share one energy, $E_{1s} + E_{2s}$. Average the repulsion $1/r_{12}$ over the two space parts, in the manner of first-order perturbation theory ([Lecture 6.2](../ch06/02-perturbation-theory.md)). Squaring $a(1)b(2) \pm b(1)a(2)$ gives two direct terms and two cross terms:

:::{important} **Singlet and triplet energies**

$$
E = E_a + E_b + J \pm K \qquad (+\ \text{singlet},\ -\ \text{triplet})
$$

$$
J = \iint |a(1)|^2\,\frac{1}{r_{12}}\,|b(2)|^2\,d\tau_1\,d\tau_2
$$

$$
K = \iint a^*(1)\,b^*(2)\,\frac{1}{r_{12}}\,b(1)\,a(2)\,d\tau_1\,d\tau_2
$$

- $J$, the **Coulomb integral**: the repulsion between the cloud $|a|^2$ and the cloud $|b|^2$
- $K$, the **exchange integral**: the cross term. It is positive, and it exists only because the electrons are identical
- The triplet lies below the singlet by $2K$
:::

```{code-cell} python
:tags: [hide-input]
# synced: helium_levels
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The configuration $1s\,2s$ of helium. The Coulomb integral raises all four states together; the exchange integral then splits them into a singlet and a triplet. Right: the measured energies above the ground state.

- **The Fermi hole lowers the triplet.** Its space part is antisymmetric, so the two electrons are never at the same place and are on average farther apart. They repel each other less.
- **Spin does not carry this energy.** The Hamiltonian contains no spin at all. Spin decides which symmetry the space part must have, and the space part decides the repulsion.
- **In helium the splitting is 0.80 eV**, so $K = 0.40$ eV. For comparison, the magnetic effects of spin in Lecture 5.3 were hundreds to thousands of times smaller.
- **This is Hund's first rule in its simplest case**: of the states of one configuration, the one with the largest total spin lies lowest.

### Shielding and penetration

#### The charge an outer electron feels

In hydrogen the energy depends on $n$ alone, and 2s and 2p are degenerate. Lecture 5.1 warned that this is special to the potential $1/r$. In lithium the third electron moves in the field of the nucleus, charge $+3$, and of the two 1s electrons around it. Far outside the core it sees $3 - 2 = 1$; deep inside it sees the bare nucleus. Treat the two core electrons as clouds $e^{-\zeta r}$ with $\zeta = 2.69$. Their potential is the one found in Lecture 6.1 for a 1s cloud, and the outer electron has the potential energy

$$
V(r) = -\frac{Z_{\text{eff}}(r)}{r}, \qquad Z_{\text{eff}}(r) = 1 + 2\,e^{-2\zeta r}\,(1 + \zeta r)
$$

This is no longer $1/r$, so the grid of [Lecture 5.1](../ch05/01-hydrogenlike-atoms.md) is needed. It is the same five lines with a new potential:

```{code-cell} python
import numpy as np
from scipy.linalg import eigh_tridiagonal

dr = 0.01; r = np.arange(1, 6001) * dr                 # radial grid in bohr, as in Lecture 5.1
zeta = 2.69                                            # the two 1s electrons of the core
Zeff = 1 + 2 * np.exp(-2 * zeta * r) * (1 + zeta * r)  # 3 at the nucleus, 1 far outside
off = -np.ones(len(r) - 1) / (2 * dr**2)

# for l = 0 take the SECOND state: the lowest is the 1s orbital, which is full
for name, l, k in (("2s", 0, 1), ("2p", 1, 0), ("3d", 2, 0)):
    diag = 1 / dr**2 - Zeff / r + l * (l + 1) / (2 * r**2)
    E = eigh_tridiagonal(diag, off, select="i", select_range=(k, k))[0][0]
    n = int(name[0])
    print(f"{name}: {27.211 * E:6.2f} eV     hydrogen, n = {n}: {-13.606 / n**2:6.2f} eV")
```

The measured binding energies of these three states of lithium are 5.39, 3.54 and 1.51 eV.

```{code-cell} python
:tags: [hide-input]
# synced: shielding_penetration
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Lithium. Top: the radial distributions of the 2s and 2p orbitals in the field of the nucleus and the $1s^2$ core (gray). Bottom: the charge felt at distance $r$, which falls from 3 at the nucleus to 1 outside the core.

- **The 2s orbital penetrates the core.** Its small inner peak, the one Lecture 5.2 pointed out, lies where the charge is close to 3. That lowers 2s well below the hydrogen value of $-3.40$ eV.
- **The 2p orbital hardly penetrates.** It vanishes at the nucleus as $r^2$, sees a charge close to 1 nearly everywhere, and stays almost hydrogenlike. The 3d orbital stays outside completely and has exactly the hydrogen energy.
- **The order within a shell is $ns < np < nd < nf$.** The red line of lithium at 671 nm, 1.85 eV, is the jump from 2p to 2s, which in hydrogen would cost nothing.
- **The model is rough but right.** Screening by a fixed core gives 4.76 and 3.43 eV against the measured 5.39 and 3.54 eV. The remainder comes from exchange with the core electrons and from letting the core adjust, which is what Lecture 7.2 adds.

:::{note} **Example: the effective charge of lithium's 2s electron**

The first ionization energy of lithium is 5.39 eV. What single charge $Z_{\text{eff}}$ would give a hydrogenlike 2s electron that energy?

A hydrogenlike level is $E_n = -Z^2\,(13.61\ \text{eV})/n^2$. Setting $13.61\,Z_{\text{eff}}^2/4 = 5.39$ eV:

$$
Z_{\text{eff}} = 2\sqrt{\frac{5.39}{13.61}} = 1.26
$$

The two inner electrons hide 1.74 of the three nuclear charges, not 2: the 2s electron spends part of its time inside them.
:::

#### Building up the periodic table

Three rules give the ground configuration of an atom:

1. **Aufbau** ("building up"): fill the orbitals from the lowest energy upward.
2. **Pauli**: at most two electrons in each orbital, with opposite spins. A subshell of given $l$ has $2l + 1$ orbitals and holds $2(2l + 1)$ electrons.
3. **Hund**: within a subshell, put electrons in different orbitals with parallel spins before pairing any.

```{code-cell} python
:tags: [hide-input]
# synced: aufbau_split
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Left: in hydrogen every orbital of a shell has the same energy. Right: in a many-electron atom penetration splits each shell by $l$, far enough that 4s falls below 3d. The heights are schematic.

The order of filling is $1s,\ 2s,\ 2p,\ 3s,\ 3p,\ 4s,\ 3d,\ 4p, \dots$ The lengths of the rows of the periodic table, 2, 8, 8, 18, are the numbers of electrons that fit before the next s orbital begins.

```{code-cell} python
:tags: [hide-input]
# synced: ionization_energies
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. First ionization energies of the elements hydrogen to krypton, coloured by block.

- **Peaks at the noble gases.** A full shell is tightly bound: its electrons shield one another poorly, so each feels a large charge.
- **Minima at the alkali metals.** The one electron outside a closed shell is well shielded and far out.
- **A rise across each row.** The nuclear charge grows by one at each step, and an electron added to the same shell cancels only part of it.
- **A dip at boron.** Its outermost electron is the first 2p, which lies above 2s: penetration.
- **A dip at oxygen.** Its fourth 2p electron is the first that must pair up in an orbital already occupied, and it loses the benefit of the Fermi hole: exchange.

### Naming the states of an atom: term symbols

#### One configuration, several energies

A configuration does not always fix the state. Carbon, $1s^2\,2s^2\,2p^2$, has two electrons to place in six 2p spin orbitals, which can be done in $6\times5/2 = 15$ ways. As in helium, the repulsion between the electrons splits these 15 states into groups of different energy, the **terms**.

A term is labelled by its total orbital angular momentum $L$ and total spin $S$. They are found by adding the angular momenta of the electrons, as Lecture 5.3 added $l$ and $s$ for one electron:

:::{important} **Term symbols**

$$
{}^{2S+1}L_J
$$

- $L$ is written as a letter: $S, P, D, F$ for $L = 0, 1, 2, 3$
- $2S + 1$ is the multiplicity: singlet, doublet, triplet
- $J$ runs from $L + S$ down to $|L - S|$; spin-orbit coupling separates these levels slightly
- A term holds $(2L + 1)(2S + 1)$ states
:::

```{code-cell} python
:tags: [hide-input]
# synced: carbon_terms
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The 15 states of the configuration $2p^2$ of carbon split into three terms, $9 + 5 + 1 = 15$. Energies measured from the ground term.

- **Two p electrons can have $L = 2, 1, 0$ and $S = 1, 0$.** Of the six combinations the Pauli principle allows three: $^3P$, $^1D$ and $^1S$. The triplet goes with the antisymmetric space part, as in helium.
- **Closed shells do not count.** A full subshell has $L = 0$ and $S = 0$, so only the open shell needs to be considered.

#### Hund's rules

For the ground term of a configuration:

1. **The largest $S$ lies lowest.** Parallel spins keep the electrons apart.
2. **For that $S$, the largest $L$ lies lowest.**
3. **$J$**: the smallest value, $|L - S|$, if the subshell is less than half full; the largest, $L + S$, if it is more than half full.

For carbon the rules give $^3P$, and with the 2p subshell less than half full, $J = 0$: the ground state is $^3P_0$.

:::{note} **Example: the ground term of nitrogen**

Nitrogen is $1s^2\,2s^2\,2p^3$. Find its ground term.

Hund's first rule: put the three 2p electrons in the three different orbitals, $m_l = +1, 0, -1$, with parallel spins.

- $S = \frac{1}{2} + \frac{1}{2} + \frac{1}{2} = \frac{3}{2}$, so the multiplicity is $2S + 1 = 4$
- $M_L = 1 + 0 - 1 = 0$, and no larger value is possible with all spins parallel, so $L = 0$: an $S$ term
- $J = \frac{3}{2}$, the only value when $L = 0$

The ground state is $^4S_{3/2}$. A half-filled subshell is round ($L = 0$), like a filled one, which is part of why nitrogen's ionization energy lies above oxygen's.
:::

The full procedure for finding all the terms of a configuration, and the selection rules between terms, are on the reference page [Angular momentum and term symbols](05-angular-momentum-and-term-symbols.md).

### What the orbital picture gives, and what it leaves

Orbitals, filled two at a time, account for the shells of the atom, the shape of the periodic table and the pattern of ionization energies. Antisymmetry adds the Fermi hole, and with it the singlet and triplet splitting and Hund's rules.

One question was passed over. The orbitals of lithium were found here by guessing a core and solving for the outer electron. But the core feels the outer electron too. Finding orbitals that are all consistent with one another, each one moving in the average field of the rest, is the Hartree-Fock method of [Lecture 7.2](02-hartree-fock.md).

### Problems

#### Problem 1: Allowed or not

For each two-electron function, say whether it is symmetric, antisymmetric or neither under exchange, and whether it can describe two electrons.

(a) $1s(1)\,1s(2)\,\alpha(1)\,\alpha(2)$

(b) $[1s(1)\,2s(2) - 2s(1)\,1s(2)]\,\alpha(1)\,\alpha(2)$

(c) $1s(1)\,2s(2)\,[\alpha(1)\,\beta(2) - \beta(1)\,\alpha(2)]$

(d) $[1s(1)\,2s(2) + 2s(1)\,1s(2)]\,[\alpha(1)\,\beta(2) + \beta(1)\,\alpha(2)]$

:::{admonition} **Solution**
:class: dropdown solution

Exchange the labels in the space part and in the spin part separately, then multiply the two signs.

(a) Space symmetric, spin symmetric: the total is **symmetric**. Not allowed. This is two electrons in the same spin orbital, $1s\,\alpha$.

(b) Space antisymmetric, spin symmetric: the total is **antisymmetric**. Allowed. It is the $M_S = +1$ state of the $1s\,2s$ triplet.

(c) The space part $1s(1)\,2s(2)$ becomes $1s(2)\,2s(1)$, a different function, so the space part is **neither**, and so is the total. Not allowed: it says that electron 1 is the one in 1s.

(d) Space symmetric, spin symmetric: **symmetric**. Not allowed. A symmetric space part must go with the singlet spin function, the one with the minus sign.
:::

#### Problem 2: Determinants

(a) Multiply out the $2\times2$ determinant built from the spin orbitals $1s\,\alpha$ and $2s\,\alpha$, and show that it is one of the triplet states of the table. (b) Write the Slater determinant for the ground state of beryllium, $1s^2\,2s^2$. How many products does it contain when multiplied out? (c) Why is there no state of beryllium with the configuration $1s^3\,2s$? (d) A determinant built from $1s\,\alpha$ and $2s\,\beta$ is antisymmetric, yet it is neither the singlet nor a triplet state of the table. Show that it is a sum of two of them.

#### Problem 3: The Fermi hole in numbers

Two particles are in a box, one in state $a$ and one in state $b$, with the space part $[a(1)b(2) \pm b(1)a(2)]/\sqrt{2}$. (a) Show that the mean square distance between them is

$$
\langle(x_1 - x_2)^2\rangle = \langle x^2\rangle_a + \langle x^2\rangle_b - 2\langle x\rangle_a\langle x\rangle_b \mp 2\,|\langle a|x|b\rangle|^2
$$

(b) Evaluate it for the box states $n = 1$ and $n = 2$, using $\langle x\rangle_n = L/2$, $\langle x^2\rangle_n = L^2\left(\frac{1}{3} - \frac{1}{2n^2\pi^2}\right)$ and $\langle 1|x|2\rangle = -16L/9\pi^2$. Compare with the numpy cell.

:::{admonition} **Solution**
:class: dropdown solution

(a) Expand $(x_1 - x_2)^2 = x_1^2 + x_2^2 - 2x_1x_2$ and average each piece. In the combination $\Psi_\pm$ each particle is half in $a$ and half in $b$, so

$$
\langle x_1^2\rangle = \langle x_2^2\rangle = \tfrac{1}{2}\left(\langle x^2\rangle_a + \langle x^2\rangle_b\right)
$$

The cross terms vanish here because $a$ and $b$ are orthogonal. For the product $x_1x_2$ the direct terms give $\langle x\rangle_a\langle x\rangle_b$ and the cross terms give $\pm\langle a|x|b\rangle\langle b|x|a\rangle$:

$$
\langle x_1x_2\rangle = \langle x\rangle_a\langle x\rangle_b \pm |\langle a|x|b\rangle|^2
$$

Putting the pieces together gives the result. The last term is the whole effect of the symmetry: with the minus sign of the antisymmetric combination it adds to the distance.

(b) $\langle x^2\rangle_1 = 0.2827\,L^2$ and $\langle x^2\rangle_2 = 0.3207\,L^2$, so the first three terms give $0.6033 - 0.5000 = 0.1033\,L^2$. The last term is $2\times(0.1801)^2 = 0.0649\,L^2$.

| space part | $\langle(x_1 - x_2)^2\rangle$ | rms distance |
| :-- | :-: | :-: |
| symmetric | $0.1033 - 0.0649 = 0.0384\,L^2$ | $0.196\,L$ |
| plain product | $0.1033\,L^2$ | $0.321\,L$ |
| antisymmetric | $0.1033 + 0.0649 = 0.1682\,L^2$ | $0.410\,L$ |

These are the three numbers printed by the cell. The same matrix element $\langle 1|x|2\rangle$ is the transition dipole of Lecture 6.3: exchange effects are large between orbitals that overlap strongly.
:::

#### Problem 4: Helium 1s2p

The configuration $1s\,2p$ of helium gives the terms $^1P$, at 21.22 eV above the ground state, and $^3P$, at 20.96 eV. (a) Find the exchange integral $K(1s, 2p)$. (b) It is smaller than $K(1s, 2s) = 0.40$ eV. Suggest why, thinking about where the two orbitals are large. (c) How many states does each term hold? Check the total against the number of ways of putting one electron in a 1s spin orbital and one in a 2p spin orbital. (d) Which of the two terms can be reached from the ground state $^1S$ by absorbing light, given that the electric field of light does not act on spin?

#### Problem 5: Effective charges down a group

The first ionization energies of lithium, sodium and potassium are 5.39, 5.14 and 4.34 eV, and their outer electrons are in 2s, 3s and 4s. (a) Find the effective charge $Z_{\text{eff}}$ of each, as in the example. (b) Perfect shielding would give 1 for all three. Why do the values rise down the group? (c) Why does the ionization energy fall anyway?

:::{admonition} **Solution**
:class: dropdown solution

(a) From $13.61\,Z_{\text{eff}}^2/n^2 = I$, $Z_{\text{eff}} = n\sqrt{I/13.61}$:

| atom | $n$ | $I$ (eV) | $Z_{\text{eff}}$ |
| :-- | :-: | :-: | :-: |
| Li | 2 | 5.39 | 1.26 |
| Na | 3 | 5.14 | 1.84 |
| K | 4 | 4.34 | 2.26 |

(b) An s orbital has inner peaks close to the nucleus. In sodium the 3s electron penetrates a core of 10 electrons around a nucleus of charge 11, in potassium a core of 18 around a charge of 19. Deep inside it feels a much larger charge than in lithium, where the nucleus has only 3. The more highly charged the nucleus, the more each visit inside the core is worth.

(c) The energy goes as $Z_{\text{eff}}^2/n^2$. From lithium to potassium $Z_{\text{eff}}$ rises by a factor 1.8, but $n$ doubles. The outer electron is in a larger orbital, farther from the nucleus, and that wins.
:::

#### Problem 6: Reading the ionization energies

Use the figure of ionization energies. (a) Explain why aluminum lies below magnesium and sulfur below phosphorus, by analogy with boron and oxygen. (b) Why are the ten elements of the d block nearly level? Think about which electron is removed and what the added d electrons do to it. (c) Gallium comes right after the d block. Its ionization energy, 6.00 eV, is almost the same as that of aluminum, 5.99 eV, although gallium is a row lower. What happened to the nuclear charge between the two?

#### Problem 7: Ground terms from Hund's rules

Find the ground term, with its $J$, of (a) oxygen, $2p^4$; (b) fluorine, $2p^5$; (c) manganese, $3d^5\,4s^2$.

:::{admonition} **Solution**
:class: dropdown solution

Place the electrons in the orbitals $m_l$ of the open subshell, one in each with spins parallel, starting from the largest $m_l$; then pair. Add up $M_S$ and $M_L$: the largest values are $S$ and $L$.

(a) Oxygen, $2p^4$. Three electrons with spin up in $m_l = +1, 0, -1$, and the fourth, spin down, in $m_l = +1$. $S = \frac{3}{2} - \frac{1}{2} = 1$ and $L = 1 + 0 - 1 + 1 = 1$: a $^3P$ term. The subshell is more than half full, so $J = L + S = 2$: $^3P_2$. Oxygen has the same term as carbon, because four p electrons are two missing ones.

(b) Fluorine, $2p^5$. Three up, and two down in $m_l = +1, 0$. $S = \frac{1}{2}$, $L = 1 + 0 - 1 + 1 + 0 = 1$: $^2P$. More than half full, so $J = \frac{3}{2}$: $^2P_{3/2}$, the term of a single missing electron.

(c) Manganese, $3d^5\,4s^2$. The 4s subshell is closed. Five d electrons, one in each of $m_l = 2, 1, 0, -1, -2$, all parallel: $S = \frac{5}{2}$, $L = 0$, $J = \frac{5}{2}$: $^6S_{5/2}$. As for nitrogen, a half-filled subshell is round.
:::

#### Problem 8: Terms and their levels

(a) List the values of $J$ for the terms $^3F$, $^2D$ and $^1G$, and the number of states in each term. Check that the levels of each term add up to $(2L + 1)(2S + 1)$, each level $J$ holding $2J + 1$ states. (b) Titanium is $3d^2\,4s^2$. Find its ground term. (c) Why is the ground term of every noble gas $^1S_0$?
