---
kernelspec:
  name: python3
  display_name: Python 3
---

# The Hartree-Fock Method

:::{note} **What you need to know**

- In the orbital picture each electron moves in the field of the nucleus and of the **average charge cloud** of the other electrons. The cloud is made of the orbitals, and the orbitals are shaped by the cloud, so neither can be found first.
- The **self-consistent field** method breaks the circle by iterating: guess the orbitals, build the field, solve for new orbitals, and repeat until they stop changing.
- With a Slater determinant in place of a plain product, the same idea gives the **Hartree-Fock equations**, $\hat{F}\phi_i = \varepsilon_i\phi_i$. Written in a basis of fixed functions they are the matrix problem of Lecture 6.1, $\mathbf{F}\mathbf{c} = \varepsilon\,\mathbf{S}\mathbf{c}$, solved over and over.
- The **orbital energies** are, to a few percent, the energies needed to remove an electron from each orbital. Photoelectron spectra measure them.
- Hartree-Fock is the best that one determinant can do. What it leaves out is **correlation**: electrons avoid each other from moment to moment, not only on average. For helium the error is 1.1 eV out of 79.

:::

### Who finds the orbitals?

[Lecture 7.1](01-multi-electron-atoms.md) described atoms with orbitals, but took the orbitals on trust. For lithium it froze the two inner electrons in guessed 1s orbitals and solved for the third in their field. That cannot be the whole story: the inner electrons feel the outer one as well.

The idea of Douglas Hartree (1928) is to treat every electron the way lithium's third electron was treated:

- each electron moves in the field of the nucleus and of the **average** charge cloud of all the others
- the clouds are the squares of the orbitals
- so the orbitals must reproduce the very field they were calculated in. A set of orbitals that does is **self-consistent**

### One electron in the cloud of the other

Helium is the smallest case. Both electrons are in the same 1s orbital $\phi$, with opposite spins.

What keeps electron 1 from having an equation of its own is the repulsion $1/r_{12}$: it depends on where electron 2 is at each instant. The step that defines the method is to replace it by its **average** over the positions of electron 2:

$$
\frac{1}{r_{12}} \quad\longrightarrow\quad J(\vec{r}_1) = \int\left|\phi(\vec{r}_2)\right|^2\,\frac{1}{r_{12}}\,d\tau_2
$$

- **This is an expectation value.** By the Born rule $|\phi(\vec{r}_2)|^2\,d\tau_2$ is the probability of finding electron 2 in the volume $d\tau_2$. Each possible position is weighted by its probability and the repulsions are added up.
- **Electron 1 now moves in a fixed potential.** $J$ depends only on its own position, so the problem is a one-electron problem again.
- **The price is paid in the same step.** Electron 1 feels electron 2 as a smeared-out cloud, and no longer responds to where electron 2 really is. That loss is the correlation discussed at the end of the lecture.

For a round cloud the average can be carried out. With $P(r) = r^2R^2$ the radial distribution of the orbital ([Lecture 5.2](../ch05/02-atomic-orbitals.md)):

$$
J(r) = \frac{1}{r}\int_0^r P(r')\,dr' + \int_r^\infty\frac{P(r')}{r'}\,dr'
$$

This is a result of electrostatics: the charge inside the distance $r$ acts as if it sat at the nucleus, and each shell outside contributes a constant.

:::{important} **The mean-field equation for helium**

$$
\Big[\,\underbrace{-\frac{1}{2}\nabla^2 - \frac{2}{r}}_{\hat{h}:\ \text{one electron and the nucleus}} + \underbrace{J(r)}_{\text{average repulsion}}\Big]\,\phi = \underbrace{\varepsilon}_{\text{orbital energy}}\,\phi
$$

- A one-electron Schrödinger equation, $(\hat{h} + J)\,\phi = \varepsilon\,\phi$
- $\hat{h}$: the kinetic energy of one electron and its attraction to the nucleus. By itself it is the Hamiltonian of He$^+$. The symbol returns in every equation below.
- $J(r)$: the repulsion from the **cloud** of the other electron. It is built from $\phi$, the function the equation is supposed to find
- $\varepsilon$ is the **orbital energy**: the energy of one electron in the atom, the $E_a$ of Lecture 7.1 with the average repulsion now included
- $\varepsilon$ is not the energy of the atom. That is the **total energy** $E$, the average of the full Hamiltonian over both electrons, worked out [below](#two-energies)
:::

```{code-cell} python
:tags: [hide-input]
# synced: mean_field_helium
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Helium. Top: the charge cloud of one 1s electron. Bottom: the potential energy of the other electron in the field of the nucleus and that cloud (orange), between the bare nucleus (dashed) and a nucleus fully screened by one electron (dotted).

- **Close to the nucleus the electron sees the full charge 2.** It is inside the cloud of its partner, and a round shell of charge exerts no force on what is inside it.
- **Far away it sees a charge of 1.** The whole cloud is then between it and the nucleus.
- **This is screening, without a fitted number.** The single charge $\zeta = 27/16$ of Lecture 6.1 was an average over this curve.

### The self-consistent field

The equation cannot be solved in one step, because $J(r)$ needs $\phi$. It can be solved in a loop:

```{code-cell} python
:tags: [hide-input]
# synced: scf_loop
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The self-consistent field (SCF) loop.

1. **Guess** the orbitals.
2. **Build the average field** from their clouds.
3. **Solve** the one-electron equation in that field. This gives new orbitals and orbital energies.
4. **Compare.** If the new orbitals differ from the old, go back to step 2 with the new ones. If they agree, the field and the orbitals are consistent with each other.

For helium the loop is a few lines added to the radial grid of [Lecture 5.1](../ch05/01-hydrogenlike-atoms.md). The first guess is no cloud at all, so the first orbital is that of He$^+$:

```{code-cell} python
import numpy as np
from scipy.linalg import eigh_tridiagonal

dr = 0.01; r = np.arange(1, 3001) * dr             # radial grid of Lecture 5.1, in bohr
off = -np.ones(len(r) - 1) / (2 * dr**2)
J = np.zeros(len(r))                                # first guess: no cloud at all

for cycle in range(8):
    # solve for one electron in the field of the nucleus (Z = 2) and the cloud
    eps, u = eigh_tridiagonal(1 / dr**2 - 2 / r + J, off, select="i", select_range=(0, 0))
    P = u[:, 0]**2 / dr                             # radial distribution of the new orbital
    # the potential of that cloud: the charge inside r, plus the shells outside r
    inside = (np.cumsum(P) - P / 2) * dr
    outside = (np.cumsum((P / r)[::-1])[::-1] - P / r / 2) * dr
    J_new = inside / r + outside
    # energy of the atom with both electrons in this orbital
    E = 2 * (eps[0] - np.sum(P * J) * dr) + np.sum(P * J_new) * dr
    print(f"cycle {cycle}:  orbital energy {27.211 * eps[0]:7.2f} eV    atom {27.211 * E:7.2f} eV")
    J = J_new                                       # the next cycle uses the new cloud
```

```{code-cell} python
:tags: [hide-input]
# synced: scf_helium
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.close(fig)
HTML(ani.to_jshtml())
```

Fig. The loop at work on helium. Left: the radial distribution of the 1s orbital, starting from the orbital of He$^+$ (dashed). Right: the energy of the atom after each cycle.

- **It settles in a handful of cycles.** The orbital swells once, because the first cloud pushes the electron outward, and then barely moves.
- **The energy is $-77.86$ eV**, and the limit for a finer grid is $-77.87$ eV. This is below the $-77.49$ eV of the best single exponential in Lecture 6.1. That function could only change its size; here the orbital is free to take any shape, and by the variational theorem more freedom can only lower the energy.
- **The orbital energy is $-24.97$ eV.** The energy needed to remove an electron from helium is 24.59 eV.
- **The energy of the atom is not the sum of the orbital energies.** Each orbital energy contains the repulsion between the two electrons, so $2\varepsilon$ counts it twice: $E = 2\varepsilon - \langle J\rangle$, derived below.

#### Try it: run the loop yourself

The widget runs the same loop one cycle at a time, for helium and for the two other atoms with two electrons in a 1s orbital: the hydride ion H$^-$ and the lithium ion Li$^+$. The dashed orange curve is the cloud that went into the cycle and made the field; the teal curve is the orbital that came out. The loop is finished when the two coincide.

```{anywidget} ../widgets/scf_loop.mjs
{}
```

- **The answer does not depend on the first guess.** The buttons after "first guess" choose the cloud that goes into the first cycle: no cloud at all, so that the first orbital is that of He$^+$, or a cloud spread about 2.5 times too far out. Run helium from each: the loop ends on the same orbital and the same energy.
- **A larger nuclear charge settles faster.** In Li$^+$ the nucleus dominates and the other electron is a small correction; three or four cycles are enough.
- **The hydride ion does not settle.** With one proton holding two electrons, the cloud of one electron nearly cancels the nucleus for the other. A tight cloud pushes the next orbital far out, a spread-out cloud lets the next one fall back in, and the loop jumps between the two forever.
- **Mixing cures it.** The button "mix" builds the next field from half the old cloud and half the new one, instead of the new one alone. The loop then takes smaller steps and settles. Helium and Li$^+$ do not need it; it only slows them down. Programs do this, in more refined ways, for every molecule. Where the hydride ion settles, against the dotted line of a hydrogen atom and a free electron, is Problem 2.

(two-energies)=
#### Two energies: the orbital and the atom

The loop prints two energies, $\varepsilon$ and $E$. Both are averages, and each follows from an equation already on this page. Recall $\hat{h} = -\frac{1}{2}\nabla^2 - 2/r$, the part of the Hamiltonian that belongs to one electron: its kinetic energy and its attraction to the nucleus.

1. **The orbital energy.** The mean-field equation reads $(\hat{h} + J)\phi = \varepsilon\,\phi$. Multiply it by $\phi$ from the left and integrate. The orbital is normalized, so the right side is $\varepsilon$:

   $$
   \varepsilon = \int\phi\,\hat{h}\,\phi\,d\tau + \int\phi\,J\,\phi\,d\tau = \langle h\rangle + \langle J\rangle
   $$

2. **The energy of the atom.** This is the average of the true Hamiltonian, $\hat{h}(1) + \hat{h}(2) + 1/r_{12}$, in the product $\Psi = \phi(1)\,\phi(2)$. Each $\hat{h}$ acts on one electron and the other orbital integrates to 1, so each gives $\langle h\rangle$:

   $$
   E = \langle h\rangle + \langle h\rangle + \iint\phi(1)^2\,\frac{1}{r_{12}}\,\phi(2)^2\,d\tau_1\,d\tau_2
   $$

3. **The last term is $\langle J\rangle$.** Do the integral over electron 2 first. It is the definition of $J(\vec{r}_1)$, and what is left averages $J$ over electron 1:

   $$
   \iint\phi(1)^2\,\frac{1}{r_{12}}\,\phi(2)^2\,d\tau_1\,d\tau_2 = \int\phi(1)^2\,J(\vec{r}_1)\,d\tau_1 = \langle J\rangle
   $$

:::{important} **Orbital energy and atom energy of helium**

$$
\underbrace{\varepsilon = \langle h\rangle + \langle J\rangle}_{\text{orbital energy: one electron}}, \qquad \underbrace{E = 2\langle h\rangle + \langle J\rangle = 2\varepsilon - \langle J\rangle}_{\text{total energy: the atom}}
$$

- $\langle h\rangle$: kinetic energy and attraction to the nucleus of one electron
- $\langle J\rangle$: the average repulsion between the two electrons
- There are two electrons but only **one** repulsion. Each $\varepsilon$ contains all of it, so $2\varepsilon$ counts it twice
:::

:::{note} **Example: taking helium's energy apart**
The loop gave $\varepsilon = -24.97$ eV and $E = -77.86$ eV. How large is the repulsion, and how large is $\langle h\rangle$?

**Solution.**

$$
\langle J\rangle = 2\varepsilon - E = 27.92\ \text{eV}, \qquad \langle h\rangle = \varepsilon - \langle J\rangle = -52.89\ \text{eV}
$$

- **The sum of the orbital energies is far off**: $2\varepsilon = -49.94$ eV against $E = -77.86$ eV.
- **The orbital has swelled.** In the orbital of He$^+$ an electron has $\langle h\rangle = -54.42$ eV and the two repel by 34.0 eV, the first-order number of [Lecture 6.2](../ch06/02-perturbation-theory.md). Each electron gives up 1.5 eV of $\langle h\rangle$ and the repulsion falls by 6.1 eV.
:::

### The Hartree-Fock equations

A product of orbitals is not an allowed wavefunction for electrons; a Slater determinant is (Lecture 7.1). Vladimir Fock repeated Hartree's argument with a determinant, asking the variational method for the orbitals that make its energy lowest.

:::{important} **The Hartree-Fock equations**

$$
\hat{F}\,\phi_i = \varepsilon_i\,\phi_i, \qquad \hat{F} = \hat{h} + \sum_j\left(2\hat{J}_j - \hat{K}_j\right)
$$

- $\hat{h} = -\frac{1}{2}\nabla^2 - Z/r$: kinetic energy and attraction to the nucleus
- $\hat{J}_j$: repulsion from the **cloud** of orbital $j$, counted twice because the orbital holds two electrons
- $\hat{K}_j$: the **exchange** term, which appears because the wavefunction is antisymmetric
- The sum runs over the occupied orbitals, for an atom or molecule with all electrons paired
- $\hat{F}$, the **Fock operator**, is built from the orbitals it determines: solve by the SCF loop
:::

- **It is the best single determinant.** No other choice of orbitals gives a determinant of lower energy.
- **The equations are the same for a molecule.** Only $\hat{h}$ changes, to include every nucleus.

#### What J and K do

Both operators are defined by what they do to an orbital $\phi_i$. For real orbitals:

$$
\hat{J}_j\,\phi_i(1) = \left[\int\phi_j(2)^2\,\frac{1}{r_{12}}\,d\tau_2\right]\phi_i(1)
$$

$$
\hat{K}_j\,\phi_i(1) = \left[\int\phi_j(2)\,\phi_i(2)\,\frac{1}{r_{12}}\,d\tau_2\right]\phi_j(1)
$$

- **$\hat{J}_j$ is a potential.** The bracket is the average repulsion from the cloud $\phi_j^2$, the $J(r)$ of helium, one for each orbital. It multiplies $\phi_i$.
- **$\hat{K}_j$ comes from the cross term.** The bracket holds the product $\phi_j\phi_i$, the cross term of Lecture 7.1, and the two orbitals have traded places: $\phi_j$ stands outside. It has no classical counterpart.
- **Exchange is the Fermi hole at work.** Electrons of the same spin stay apart (Lecture 7.1), so an electron feels less repulsion from them than from a smooth cloud. $-\hat{K}_j$ is that reduction.
- **Their averages are the integrals of Lecture 7.1.** $\langle\phi_i|\hat{J}_j|\phi_i\rangle$ is the Coulomb integral $J$ of the two orbitals and $\langle\phi_i|\hat{K}_j|\phi_i\rangle$ is the exchange integral $K$.

:::{note} **Example: helium gives back the mean-field equation**

Helium has one filled orbital, so the sum has one term and $i = j$. Put $\phi_j = \phi_i = \phi$ in the two definitions: the brackets become the same integral and the function outside is the same, so

$$
\hat{K}\phi = \hat{J}\phi \quad\Longrightarrow\quad \hat{F} = \hat{h} + 2\hat{J} - \hat{K} = \hat{h} + \hat{J}
$$

This is the mean-field equation for helium. Of the two clouds counted by $2\hat{J}$, exchange removes one: the electron's own. **No electron repels itself.**
:::

### In a basis: the matrix problem of Lecture 6.1

A grid works for an atom, which is round. Programs for molecules use the linear variational method of [Lecture 6.1](../ch06/01-variational-method.md) in its place: each orbital is a combination of fixed **basis functions** $f_\mu$, usually Gaussians centered on the nuclei, and only the coefficients are unknown.

:::{important} **Hartree-Fock in a basis**

$$
\phi_i = \sum_\mu c_{\mu i}\,f_\mu \quad\Longrightarrow\quad \mathbf{F}\,\mathbf{c} = \varepsilon\,\mathbf{S}\,\mathbf{c}
$$

- $F_{\mu\nu} = \langle f_\mu|\hat{F}|f_\nu\rangle$ and $S_{\mu\nu} = \langle f_\mu|f_\nu\rangle$: the matrices $\mathbf{H}$ and $\mathbf{S}$ of Lecture 6.1, with $\hat{F}$ as the Hamiltonian
- $\mathbf{F}$ depends on the coefficients, so the eigenvalue problem is solved **once per cycle** of the loop
- $N$ basis functions give $N$ orbitals. The lowest are filled, two electrons each; the rest are empty
:::

#### Helium in a few Gaussians

For helium the basis functions can be Gaussians $e^{-ar^2}$ centered on the nucleus, the functions that built hydrogen's orbital in Lecture 6.1. Every integral between them has a closed form, so the whole method fits in a short function. The only new ingredient is the array `g`: the repulsion between the product of two basis functions and the product of two others. With it, the field of the cloud becomes a matrix $\mathbf{J}$, and for helium $\mathbf{F} = \mathbf{h} + \mathbf{J}$.

```{code-cell} python
from scipy.linalg import eigh

def helium(a):
    """Hartree-Fock energy of helium (eV) in the Gaussians exp(-a r^2)"""
    p = a[:, None] + a[None, :]
    S = (np.pi / p)**1.5                                     # overlap
    h = 3 * a[:, None] * a[None, :] / p * S - 4 * np.pi / p  # kinetic energy and attraction to the nucleus
    g = 2 * np.pi**2.5 / (p[:, :, None, None] * p[None, None] * np.sqrt(p[:, :, None, None] + p[None, None]))
    J = np.zeros_like(S)                                     # first guess: no cloud
    for cycle in range(40):
        eps, c = eigh(h + J, S)                              # F c = eps S c, the solver of Lecture 6.1
        c = c[:, 0]                                          # the filled orbital
        J = np.einsum("mnls,l,s->mn", g, c, c)               # the field of its cloud, as a matrix
    return 27.2114 * (2 * c @ h @ c + c @ J @ c)

# the best exponents for 1 to 6 Gaussians
best = {1: [0.767], 2: [0.5321, 4.0978], 3: [0.3829, 1.9989, 13.6231], 4: [0.2976, 1.2399, 5.7689, 38.3549],
        5: [0.2446, 0.8741, 3.3186, 14.7644, 98.0783], 6: [0.2089, 0.6671, 2.2124, 7.9911, 35.174, 234.06]}
for n, a in best.items():
    print(f"{n} Gaussians:  E = {helium(np.array(a)):7.2f} eV")
```

```{code-cell} python
:tags: [hide-input]
# synced: basis_limit
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The Hartree-Fock energy of helium with the orbital built from 1 to 6 Gaussians (one Gaussian gives $-62.61$ eV, off the scale).

- **More functions, lower energy**, as in Lecture 6.1: the old answer stays available with the new coefficient zero.
- **The energy approaches the Hartree-Fock limit, not the exact energy.** Six Gaussians give $-77.86$ eV, the grid gave the same, and no number of functions will pass $-77.87$ eV.
- **Two errors, two cures.** The gap to the orange line is the fault of the **basis** and closes with more functions. The gap from the orange line to the exact energy is the fault of the **method**, one determinant, and no basis can close it. It is the subject of the last section.

#### A quantum chemistry program

This is the whole calculation in a quantum chemistry program. Here it is for three atoms with the program PySCF, using a standard set of Gaussians:

```{code-cell} python
from pyscf import gto, scf

for atom in ("He", "Ne", "Ar"):
    mol = gto.M(atom=f"{atom} 0 0 0", basis="cc-pvqz", verbose=0)   # the atom and its Gaussians
    mf = scf.RHF(mol).run()                                         # the SCF loop
    filled = 27.2114 * mf.mo_energy[: mol.nelectron // 2]           # occupied orbital energies, eV
    levels = ", ".join(f"{e:.1f}" for e in np.unique(filled.round(1)))
    print(f"{atom}:  E = {27.2114 * mf.e_tot:10.2f} eV    orbital energies (eV): {levels}")
```

- **Helium agrees with the grid and with the six Gaussians**: $-77.87$ eV here, $-77.86$ eV there. Very different sets of functions, one answer.
- **The orbital energies come in shells.** Neon has three, for 1s, 2s and 2p; argon has five.

The shells can be seen in the orbitals themselves. Add up the radial distributions of the nine filled orbitals of argon, two electrons in each:

```{code-cell} python
:tags: [hide-input]
# synced: argon_shells
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The radial distribution of the 18 electrons of argon from Hartree-Fock (black), and the parts that come from the orbitals with $n = 1$, 2 and 3.

- **Three peaks, three shells**, holding 2, 8 and 8 electrons.
- **The inner shells are pulled far in.** The 1s electrons feel nearly the whole nuclear charge of 18, and their peak lies near $a_0/18$. In hydrogen it lies at $a_0$.
- **The orbitals keep hydrogen's node counts, not its sizes.** The 3s and 3p orbitals have small inner peaks under the $n = 2$ shell: the penetration of Lecture 7.1.

### Orbital energies are ionization energies

Remove one electron from orbital $i$ and suppose that the other orbitals stay as they were. The energy of the atom then rises by exactly $-\varepsilon_i$ (**Koopmans' theorem**). The orbital energies can therefore be checked against experiment, one at a time.

The experiment is the photoelectric effect of [Lecture 1.3](../ch01/03-photoelectric-effect.md), done on a gas with X-rays: a photon of energy $h\nu$ ejects an electron, and the kinetic energy of the electron tells how strongly it was bound,

$$
E_{\text{kin}} = h\nu - E_{\text{binding}}, \qquad E_{\text{binding}} \approx -\varepsilon_i
$$

```{code-cell} python
:tags: [hide-input]
# synced: koopmans
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The binding energy of every orbital of helium, neon and argon: Hartree-Fock orbital energies against measured values, on logarithmic scales. Points on the dashed line would agree exactly.

- **The agreement holds over three powers of ten**, from the 16 eV of argon's 3p to the 3200 eV of its 1s, to within a few percent.
- **Shells are measured facts.** A photoelectron spectrum of argon has five groups of electrons and no others. Orbitals are a model, but their energies are observed.
- **Two errors partly cancel.** When an electron leaves, the remaining orbitals contract, which makes ionization easier than Koopmans' theorem says. Correlation, which Hartree-Fock omits, is larger in the atom than in the ion and makes it harder (Problem 6).

:::{note} **Example: photoelectrons from neon**

Neon gas is struck by X-rays of energy 1253.6 eV. Predict the kinetic energies of the electrons ejected from the 1s, 2s and 2p orbitals, using the Hartree-Fock orbital energies $-891.8$, $-52.5$ and $-23.1$ eV.

$E_{\text{kin}} = h\nu + \varepsilon_i$:

| orbital | predicted $E_{\text{kin}}$ (eV) | measured (eV) |
| :-- | :-: | :-: |
| 1s | $1253.6 - 891.8 = 361.8$ | 383.4 |
| 2s | $1253.6 - 52.5 = 1201.1$ | 1205.1 |
| 2p | $1253.6 - 23.1 = 1230.5$ | 1232.0 |

Three peaks, as observed. The 1s electron shows the largest error, 22 eV out of 870: when an inner electron is torn out, the others relax the most.
:::

#### One orbital, four surroundings: the chemical shift

An inner orbital takes no part in bonding, but its energy still depends on the surroundings of its atom. Ethyl trifluoroacetate, $\text{CF}_3\text{COOCH}_2\text{CH}_3$, has four carbon atoms, each with different neighbors:

```{code-cell} python
:tags: [hide-input]
# synced: esca_shift
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The carbon 1s photoelectron lines of ethyl trifluoroacetate. The positions are measured [@travnikova2019]; the four peaks are drawn with equal height and width.

- **Four lines from one kind of orbital.** The binding energy of a carbon 1s electron runs from 291.5 eV in the $\text{CH}_3$ group to 298.9 eV in the $\text{CF}_3$ group.
- **Electronegative neighbors raise the binding energy.** Three fluorine atoms pull valence electrons away from their carbon. Those electrons shielded the 1s orbital a little; with less shielding it feels more of the nucleus. The carbon bonded to two oxygens comes next, then the one bonded to one oxygen.
- **This is the chemical shift.** It makes photoelectron spectroscopy a tool for analysis: the lines tell which elements are present, and their shifts tell how each atom is bonded.

### What Hartree-Fock leaves out: correlation

```{code-cell} python
:tags: [hide-input]
# synced: helium_ladder
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. The ground-state energy of helium, one improvement at a time: two orbitals of He$^+$; one exponential with its charge adjusted (Lecture 6.1); Hartree-Fock; exact.

Hartree-Fock is where the orbital picture ends: no single product or determinant can do better. The exact energy is still lower.

#### Independent electrons

The reason is in the wavefunction itself. For helium it is a product, so the probability of finding electron 1 at one place and electron 2 at another is a product too:

$$
P(1, 2) = |\phi(\vec{r}_1)|^2\,|\phi(\vec{r}_2)|^2
$$

A probability that factors describes **independent** events, like two dice. Finding electron 1 somewhere tells nothing about electron 2.

```{code-cell} python
:tags: [hide-input]
# synced: coulomb_hole
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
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
plt.show()
```

Fig. Helium, with electron 1 known to be at the dot, 0.6 $a_0$ from the nucleus. The maps show where electron 2 is then found, in a plane through the nucleus. Left: Hartree-Fock. Middle: a wavefunction that contains the distance between the electrons, $e^{-\zeta(r_1 + r_2)}(1 + c\,r_{12})$. Right: the difference, red where electron 2 has become less likely and teal where more.

- **In Hartree-Fock the cloud of electron 2 is round**, centered on the nucleus, wherever electron 1 is.
- **In the atom electron 2 keeps away.** It is found less often on the side where electron 1 is and more often on the far side. The depleted region is the **Coulomb hole**.
- **The effect is small and it pays.** The two maps look alike; the difference is a few percent. A wavefunction with this one extra factor has the energy $-78.68$ eV, recovering 0.8 of the missing 1.14 eV.
- **Compare the Fermi hole of Lecture 7.1.** That one comes from antisymmetry, acts between electrons of the same spin, and is fully present in Hartree-Fock. The Coulomb hole comes from the repulsion, acts between any two electrons, and is absent.

#### The correlation energy

:::{important} **Correlation energy**

$$
E_{\text{corr}} = E_{\text{exact}} - E_{\text{HF}}
$$

- Always negative
- For helium: $-79.01 - (-77.87) = -1.14$ eV
:::

- **Each electron sees only the average of the others.** In the atom, two electrons of opposite spin dodge each other from moment to moment. In the Hartree-Fock wavefunction of helium the position of one electron tells nothing about the other.
- **Electrons of the same spin are already kept apart**, by the antisymmetry. Correlation is mostly a matter of opposite spins.
- **A small fraction, a chemical amount.** 1.14 eV is 1.4% of helium's energy. It is also 110 kJ/mol, the size of a weak chemical bond, and it grows with every pair of electrons. Chemistry lives on energy differences of this size.

| Hartree-Fock does well | Hartree-Fock does poorly |
| :-- | :-- |
| total energies, to about 1% | bond energies, often too small by a third or more |
| shapes and sizes of orbitals, shell structure | breaking a bond into atoms |
| orbital energies, ionization energies | attraction between closed-shell atoms (dispersion, Lecture 6.2) |
| bond lengths and molecular shapes, to a few percent | |

The methods that add correlation start from the Hartree-Fock answer, and each uses a tool of Chapter 6:

| method | idea | tool |
| :-- | :-- | :-- |
| MP2 | treat the difference between the true repulsion and the average field as a perturbation, to second order | [Lecture 6.2](../ch06/02-perturbation-theory.md) |
| configuration interaction | mix several determinants, with coefficients found by a matrix eigenvalue problem | [Lecture 6.1](../ch06/01-variational-method.md) |
| density functional theory | keep one determinant, and replace exchange and correlation by a function of the electron density | a model, fitted and tested |

### From atoms to molecules

Nothing in the Hartree-Fock equations is special to an atom. Put several nuclei in $\hat{h}$, center Gaussians on each of them, and the same loop returns orbitals that spread over the whole molecule: **molecular orbitals**. The next lecture starts with the smallest molecule, where two basis functions are enough and the matrix problem is the two-level problem of Lecture 6.1.

:::{seealso} Computational lab
[Atoms with Hartree-Fock](../demos/11-demo-hartree-fock.md) runs these calculations in a Colab notebook: the ionization energies of hydrogen to argon, the two errors (basis and method), photoelectron spectra and the chemical shift. [Hylleraas and the Helium Atom](../demos/18-demo-hylleraas-helium.md) recovers the correlation energy of helium by writing $r_{12}$ into the wavefunction, and draws the Coulomb hole from a wavefunction good to five figures.
:::

### Problems

#### Problem 1: The potential of a 1s cloud

For a 1s orbital $e^{-\zeta r}$ the integrals in $J(r)$ can be done by hand, with the result

$$
J(r) = \frac{1}{r} - e^{-2\zeta r}\left(\frac{1}{r} + \zeta\right)
$$

(a) Find $J(r)$ far from the nucleus and at the nucleus. (b) Write the potential energy $-2/r + J(r)$ of an electron of helium in both limits, and say what charge it appears to see. (c) Evaluate $J(0)$ in eV for $\zeta = 27/16$.

:::{admonition} **Solution**
:class: dropdown solution

(a) Far away the exponential is gone and $J \to 1/r$: the cloud looks like one unit of charge at the nucleus. Near the nucleus expand $e^{-2\zeta r} \approx 1 - 2\zeta r$:

$$
J(r) \approx \frac{1}{r} - (1 - 2\zeta r)\left(\frac{1}{r} + \zeta\right) = \frac{1}{r} - \frac{1}{r} - \zeta + 2\zeta + \dots \;\to\; \zeta
$$

The two terms in $1/r$ cancel, and $J$ is finite at the nucleus: $J(0) = \zeta$.

(b) Far away, $-2/r + 1/r = -1/r$: a charge of 1. Close in, $-2/r + \zeta$: the full charge 2, with the energy raised by a constant. A constant exerts no force, which is the statement that the electron is inside its partner's cloud. These are the two limits of the orange curve in the figure.

(c) $J(0) = 27/16 = 1.69\,E_h = 45.9$ eV.
:::

#### Problem 2: Other two-electron ions

The numpy cell solves helium because of one number, the 2 in `- 2 / r`. (a) Change it to 3 and find the Hartree-Fock energy and orbital energy of Li$^+$. The measured energy needed to remove an electron from Li$^+$ is 75.64 eV. (b) Change it to 1 for the hydride ion H$^-$. The loop no longer settles: the loosely held cloud sloshes in and out from one cycle to the next. Replace the last line by `J = 0.5 * (J + J_new)`, which mixes the old cloud with the new, and run 30 cycles. Compare the energy with that of a hydrogen atom plus a free electron, $-13.61$ eV (the widget in the text runs the same two loops). What does Hartree-Fock say about whether H$^-$ exists? (c) H$^-$ does exist; its exact energy is $-14.36$ eV. What holds it together?

#### Problem 3: Why the energies do not add

For helium, Hartree-Fock gives the orbital energy $\varepsilon = -0.9179\,E_h$ and the total energy $E = -2.8617\,E_h$. Write $\langle h\rangle$ for the average of $\hat{h}$ in the orbital and $\langle J\rangle$ for the average repulsion. (a) Express $\varepsilon$ and $E$ in terms of $\langle h\rangle$ and $\langle J\rangle$. (b) Solve for the two averages. (c) Why is $\langle h\rangle$ not $-2\,E_h$, the energy of He$^+$?

:::{admonition} **Solution**
:class: dropdown solution

(a) The orbital energy is the energy of one electron: its own $\langle h\rangle$ plus its repulsion from the other,

$$
\varepsilon = \langle h\rangle + \langle J\rangle
$$

The atom has two electrons and one repulsion between them:

$$
E = 2\langle h\rangle + \langle J\rangle = 2\varepsilon - \langle J\rangle
$$

Adding the two orbital energies counts the repulsion once for each electron, twice in all.

(b) $\langle J\rangle = 2\varepsilon - E = -1.8358 + 2.8617 = 1.0259\,E_h = 27.9$ eV, and $\langle h\rangle = \varepsilon - \langle J\rangle = -1.9438\,E_h$.

(c) $-2\,E_h$ is the lowest value $\langle h\rangle$ can have, reached with the orbital of He$^+$. The Hartree-Fock orbital is more spread out. It gives up 0.056 $E_h$ in $\langle h\rangle$ for each electron in order to lower the repulsion, from the 1.25 $E_h$ of two He$^+$ orbitals to 1.03 $E_h$. The trade pays: the total drops from $-2.750$ to $-2.862\,E_h$.
:::

#### Problem 4: Photoelectrons from argon

Argon is struck by X-rays of energy 1486.6 eV. The Hartree-Fock orbital energies of argon are $-3227.5$ (1s), $-335.3$ (2s), $-260.4$ (2p), $-34.8$ (3s) and $-16.1$ eV (3p). (a) Which orbitals can these photons ionize? (b) Predict the kinetic energy of the electrons from each. (c) The measured binding energies are 326.3, 248.6, 29.2 and 15.8 eV. Which prediction is worst in percent? (d) Each peak has a different height. Which do you expect to be stronger, 2p or 2s, from the number of electrons alone?

#### Problem 5: How large is correlation?

The Hartree-Fock and exact energies of neon are $-128.547$ and $-128.938\,E_h$. (a) Find the correlation energy of neon in $E_h$, in eV and as a percentage of the total. Compare with helium. (b) Neon has five pairs of electrons. Estimate the correlation energy for each pair. (c) A typical bond energy is 4 eV. Explain why a method that is right to 0.3% in the total energy can still fail badly for chemistry.

:::{admonition} **Solution**
:class: dropdown solution

(a) $E_{\text{corr}} = -128.938 + 128.547 = -0.391\,E_h = -10.6$ eV, which is 0.30% of the total. For helium: $-0.042\,E_h = -1.14$ eV, 1.4%. As a fraction it shrinks, because the total energy grows very fast with the nuclear charge; as an energy it has grown ninefold.

(b) About $10.6/5 \approx 2$ eV for each pair in neon, against 1.1 eV for helium's single pair. As a rule of thumb, correlation is worth 1 to 2 eV for every pair of electrons.

(c) Chemistry depends on differences: the energy of a molecule minus that of its atoms, or of products minus reactants. The total energies are thousands of eV and the differences a few eV. An error of 0.3% of the total is ten eV, more than the bond itself. It would not matter if the error were the same on both sides of the difference, but it is not: making a bond pairs up electrons in the same region, and breaking it separates them, so the correlation energy changes by an amount comparable to the bond energy. Hartree-Fock bond energies are often too small by a third or more, and a few molecules, F$_2$ among them, come out not bound at all.
:::

#### Problem 6: Two ways to compute an ionization energy

For helium $\varepsilon = -24.98$ eV, $E_{\text{HF}} = -77.87$ eV and the measured ionization energy is 24.59 eV. The ion He$^+$ has one electron and the exact energy $-54.42$ eV. (a) Compute the ionization energy as the difference $E(\text{He}^+) - E_{\text{HF}}(\text{He})$. (b) This lets the remaining electron relax, which Koopmans' theorem does not. Why is the result further from experiment than $-\varepsilon$? Think about which of the two energies in the difference has a correlation error. (c) What would the difference be with the exact energy of helium, $-79.01$ eV?

#### Problem 7: Counting the integrals

The repulsion terms of $\mathbf{F}$ are built from integrals over four basis functions, $\iint\chi_\mu(1)\chi_\nu(1)\,\frac{1}{r_{12}}\,\chi_\lambda(2)\chi_\sigma(2)\,d\tau_1 d\tau_2$. (a) How many are there for $N$ basis functions, before any symmetry is used? (b) Exchanging $\mu$ with $\nu$, $\lambda$ with $\sigma$, or the two pairs with each other, leaves the integral unchanged. Roughly how many are distinct? (c) Evaluate for water with a small basis ($N = 7$), a modest one ($N = 58$), and a protein fragment with $N = 5000$. (d) What does doubling the size of a molecule do to the work?

:::{admonition} **Solution**
:class: dropdown solution

(a) Each of the four indices runs over $N$ functions: $N^4$.

(b) The three exchanges can each be made or not, giving up to $2^3 = 8$ arrangements with the same value. About $N^4/8$ are distinct.

(c)

| $N$ | $N^4/8$ |
| :-: | :-: |
| 7 | 300 |
| 58 | $1.4\times10^6$ |
| 5000 | $7.8\times10^{13}$ |

(d) Twice the atoms means twice the basis functions and $2^4 = 16$ times the integrals. This steep growth is why the choice of basis matters and why most of the effort in a Hartree-Fock program goes into the two-electron integrals. For large molecules most of them are negligible, since basis functions on distant atoms do not overlap, and programs skip those.
:::

#### Problem 8: Three questions about the method

(a) The loop needs a first guess. Would a different guess give a different answer? Try it in the numpy cell by starting from `J = 1 / (r + 1)` and comparing the final energies. (b) Apply the Hartree-Fock equations to the hydrogen atom, which has one electron in one spin orbital, so that the repulsion terms reduce to $\hat{J} - \hat{K}$ for that orbital. Using the fact that no electron repels itself, show that Hartree-Fock is exact for hydrogen. (c) Why can the Hartree-Fock energy never fall below the exact energy, and what does that say about the sign of the correlation energy?
