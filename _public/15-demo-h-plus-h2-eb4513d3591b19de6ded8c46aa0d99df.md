---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Classic Recreated, the Reaction H + H$_2$

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-h-plus-h2.ipynb)








```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import minimize_scalar
from pyscf import gto, scf, fci

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
KCAL = 627.5095                                   # one hartree in kcal/mol
CM = 219474.63                                    # one hartree in cm^-1
AMU = 1822.888                                    # one atomic mass unit in electron masses
FS = 0.0241888                                    # one atomic unit of time in femtoseconds
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
```

:::{note} **What this lab does**

- The simplest chemical reaction is an atom exchange, H + H$_2$ $\to$ H$_2$ + H: one bond breaks while another forms. In 1964 and 1965 Karplus, Porter and Sharma built a potential energy surface for it and followed classical trajectories across that surface, collision by collision [@porter1964; @karplus1965]. Reaction dynamics as a computational science starts there.
- This lab repeats their program with today's tools. The surface is computed from first principles with [PySCF](https://pyscf.org/), the trajectories are a few lines of numpy, and the rate constant comes from transition-state theory.
- **Experiment 1**: the surface. Where is the pass between the two valleys, and how high is it?
- **Experiment 2**: trajectories. Which collisions react?
- **Experiment 3**: the rate constant, from a formula that uses every model system of Chapter 4.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. Building the surface takes about 15 seconds on a laptop and about a minute in Colab; everything after it is quick.

## Experiment 1: the surface

The Born-Oppenheimer approximation of [Lecture 7.3](../ch07/03-chemical-bond.md) holds the nuclei still and solves the electrons. For a diatomic the result is a curve $E(R)$. Three atoms on a line, A, B, C, have two distances, $r_1$ (A to B) and $r_2$ (B to C), and the result is a **surface** $E(r_1, r_2)$.

There are only three electrons, so the calculation can use every determinant the basis allows (`FCI`, full configuration interaction): the exact answer in the basis.

```{code-cell} python
def h3(r1, r2, bend=0.0):
    """Energy (hartree) of three H atoms: A-B distance r1, B-C distance r2 (bohr).
    `bend` moves the middle atom off the line."""
    mol = gto.M(atom=[("H", (-r1, 0, 0)), ("H", (0, bend, 0)), ("H", (r2, 0, 0))],
                unit="Bohr", basis="cc-pvdz", spin=1, verbose=0)
    return fci.FCI(scf.ROHF(mol).run()).kernel()[0]

grid = np.concatenate([np.arange(0.9, 3.31, 0.2), [3.7, 4.2, 4.8, 5.6, 6.5]])      # bohr
V = np.zeros((len(grid), len(grid)))
for i, r1 in enumerate(grid):
    for j, r2 in enumerate(grid[i:], start=i):    # the surface is symmetric: E(r1, r2) = E(r2, r1)
        V[i, j] = V[j, i] = h3(r1, r2)

surface = RectBivariateSpline(grid, grid, V)      # a smooth surface through the 171 calculations
r_max = grid[-1]

def pes(r1, r2, **derivative):
    """The surface (hartree), or one of its derivatives (dx=1 is the slope along r1)."""
    r1, r2 = np.minimum(r1, r_max), np.minimum(r2, r_max)
    return surface.ev(r1, r2, **derivative).reshape(np.shape(r1 + r2))
```

Two places on the surface matter most: the **reactant valley**, where A is far away and BC is an H$_2$ molecule, and the **saddle point**, the lowest pass between the two valleys. By symmetry the pass lies on the diagonal $r_1 = r_2$.

```{code-cell} python
m = 1.00783 * AMU                                 # mass of one H atom

valley = minimize_scalar(lambda r: pes(r_max, r), bounds=(1.2, 1.7), method="bounded")
r_e, E_reactants = valley.x, valley.fun           # H + H2
omega = np.sqrt(pes(r_max, r_e, dy=2) / (m / 2))  # vibration of H2: curvature over reduced mass

saddle = minimize_scalar(lambda r: pes(r, r), bounds=(1.4, 2.2), method="bounded")
r_s, barrier = saddle.x, saddle.fun - E_reactants

print(f"H2:      bond length {r_e:.3f} bohr, vibration {omega * CM:.0f} cm^-1, zero-point energy {omega / 2 * EV:.3f} eV")
print(f"saddle:  r1 = r2 = {r_s:.3f} bohr, barrier {barrier * EV:.3f} eV = {barrier * KCAL:.2f} kcal/mol")
```

```{code-cell} python
:tags: [hide-input]

fine = np.linspace(0.9, 5.5, 180)
R1, R2 = np.meshgrid(fine, fine, indexing="ij")
Z = (pes(R1, R2) - E_reactants) * EV

# the floor of the valleys: for each value of r1 - r2, the best r1 + r2
diff = np.linspace(-3.6, 3.6, 73)
total = np.array([minimize_scalar(lambda s: pes((s + d) / 2, (s - d) / 2),
                                  bounds=(abs(d) + 2.2, abs(d) + 4.4), method="bounded").x for d in diff])
floor1, floor2 = (total + diff) / 2, (total - diff) / 2

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.5), gridspec_kw={"width_ratios": [1, 0.9]})
ax.contourf(R1, R2, Z, levels=np.arange(0, 3.01, 0.25), cmap="Greys", extend="max", alpha=0.6)
ax.contour(R1, R2, Z, levels=np.arange(0, 3.01, 0.25), colors="k", linewidths=0.4)
ax.plot(floor1, floor2, color=PURPLE, lw=2)
ax.plot(r_s, r_s, "x", color=CARDINAL, ms=9, mew=2.5)
ax.set_xlabel("$r_1$, A to B ($a_0$)")
ax.set_ylabel("$r_2$, B to C ($a_0$)")
ax.text(4.4, 1.9, "A + BC", color=PURPLE, ha="center")
ax.text(1.95, 4.4, "AB + C", color=PURPLE, rotation=90, va="center")
ax.set_aspect("equal")
ax2.plot(floor1 - floor2, (pes(floor1, floor2) - E_reactants) * EV, color=PURPLE, lw=2)
ax2.plot(0, barrier * EV, "x", color=CARDINAL, ms=9, mew=2.5)
ax2.set_xlabel("$r_1 - r_2$ ($a_0$)")
ax2.set_ylabel("energy along the valley floor (eV)")
ax2.set_ylim(-0.05, 0.6)
ax2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Two valleys and a pass.** At the lower right, A is far away and BC vibrates across its valley. At the upper left, AB is the molecule. The purple line follows the valley floor from one to the other, over the saddle point (the red cross).
- **The barrier is 0.44 eV**, 10.2 kcal/mol, a tenth of the 4.5 eV needed to break H$_2$ outright. The new bond forms while the old one breaks.
- **At the saddle** both distances are 1.78 $a_0$, a quarter longer than the bond of H$_2$: neither bond is whole.
- The best calculations give 9.61 kcal/mol at 1.757 $a_0$ [@diedrich1992]. The small basis used here accounts for the difference.

The same surface in three dimensions, drawn up to 1.2 eV: two valleys that meet at the pass. Drag to turn it:

```{code-cell} python
:tags: [hide-input]

import plotly.graph_objects as go

top = 1.2                                         # eV: draw the valleys, leave out the high ground
figure = go.Figure([
    go.Surface(x=fine, y=fine, z=np.where(Z < top, Z, np.nan).T, colorscale=[[0, TEAL], [1, "#f4f4f4"]], showscale=False,
               contours=dict(z=dict(show=True, start=0, end=top, size=0.1, color="#444", width=1))),
    go.Scatter3d(x=floor1, y=floor2, z=(pes(floor1, floor2) - E_reactants) * EV + 0.03, mode="lines",
                 line=dict(color=PURPLE, width=8), name="valley floor"),
    go.Scatter3d(x=[r_s], y=[r_s], z=[barrier * EV + 0.04], mode="markers",
                 marker=dict(color=CARDINAL, size=6), name="saddle point")])
figure.update_layout(width=640, height=460, margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
                     scene=dict(xaxis_title="r1 (bohr)", yaxis_title="r2 (bohr)", zaxis_title="energy (eV)",
                                aspectratio=dict(x=1, y=1, z=0.45),
                                camera=dict(eye=dict(x=0.95, y=0.95, z=1.6))))
figure.show()
```

## Experiment 2: trajectories

Karplus, Porter and Sharma treated the three nuclei as classical particles: Newton's equations, with the force on each atom given by the slope of the surface. The quantum mechanics enters once, at the start: the molecule is given its **zero-point energy** $\frac{1}{2}\hbar\omega$ ([Lecture 4.2](../ch04/02-quantum-harmonic-oscillator.md)). This mixture is called a quasi-classical trajectory.

```{code-cell} python
def forces(x):
    """Forces on atoms A, B, C (rows of x) from the slopes of the surface."""
    r1, r2 = x[1] - x[0], x[2] - x[1]
    g1 = np.where(r1 < r_max, pes(r1, r2, dx=1), 0.0)     # dE/dr1; flat beyond the edge of the grid
    g2 = np.where(r2 < r_max, pes(r1, r2, dy=1), 0.0)
    return np.array([g1, g2 - g1, -g2])

def collide(E_coll, phase, quanta=0, dt=4.0, steps=6000):
    """Atom A hits molecule BC on a line. E_coll: collision energy in eV. phase (0 to 1): where the
    vibration of BC is when A arrives. Arrays run many collisions at once. Returns r1(t), r2(t) in bohr."""
    E_coll, phase = np.broadcast_arrays(np.atleast_1d(E_coll) / EV, np.atleast_1d(phase))
    v_rel = np.sqrt(2 * E_coll / (2 * m / 3))             # speed of A relative to BC
    u = np.sqrt(2 * (quanta + 0.5) * omega / (m / 2))     # speed of the BC vibration at the bottom of its well
    start = 6.0 + phase * v_rel * 2 * np.pi / omega       # a later start shifts the phase of the vibration
    x = np.array([-start, np.zeros_like(start), np.full_like(start, r_e)])
    v = np.array([2 * v_rel / 3, -v_rel / 3 - u / 2, -v_rel / 3 + u / 2])      # center of mass at rest
    path, F = [x.copy()], forces(x)
    for step in range(steps):                             # velocity Verlet
        v += 0.5 * dt * F / m
        x += dt * v
        F = forces(x)
        v += 0.5 * dt * F / m
        if step % 4 == 0:
            path.append(x.copy())                         # store every fourth step
        if step > 500 and np.all(np.maximum(x[1] - x[0], x[2] - x[1]) > 7.5):
            break                                         # every collision is over
    path = np.array(path)
    return path[:, 1] - path[:, 0], path[:, 2] - path[:, 1]
```

Two collisions, one a little below the energy that is needed and one a little above:

```{code-cell} python
slow = collide(0.25, 0.3)                         # collision energy in eV, phase
fast = collide(0.45, 0.3)
for name, (r1, r2) in (("0.25 eV", slow), ("0.45 eV", fast)):
    print(f"{name}: at the end r1 = {r1[-1, 0]:.1f}, r2 = {r2[-1, 0]:.1f} bohr:",
          "A-B is the molecule, reaction" if r1[-1, 0] < r2[-1, 0] else "B-C is still the molecule, no reaction")
```

```{code-cell} python
:tags: [hide-input]

fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.7), sharey=True)
for ax, (r1, r2), color, name in zip(axes, (slow, fast), (TEAL, ORANGE), ("0.25 eV: turned back", "0.45 eV: reaction")):
    ax.contour(R1, R2, Z, levels=np.arange(0, 3.01, 0.25), colors=GRAY, linewidths=0.5)
    ax.plot(r1[:, 0], r2[:, 0], color=color, lw=1.6)
    ax.plot(r_s, r_s, "x", color=CARDINAL, ms=8, mew=2)
    ax.set_title(name, loc="left", fontsize=10)
    ax.set_xlabel("$r_1$, A to B ($a_0$)")
    ax.set_xlim(0.9, 5.5)
    ax.set_ylim(0.9, 5.5)
    ax.set_aspect("equal")
axes[0].set_ylabel("$r_2$, B to C ($a_0$)")
plt.tight_layout()
plt.show()
```

- **The path wiggles across the valley**: that is the vibration of the molecule, carrying its zero-point energy.
- **At 0.25 eV** the path climbs toward the pass, stops short and runs back out the way it came.
- **At 0.45 eV** it crosses the pass and leaves through the other valley. The wiggle is now the vibration of the new molecule, AB.
- In these coordinates the path is not that of a ball rolling on the surface, because the two distances share the middle atom. Axes skewed at 60° would make it one.

The reactive collision, atom by atom:

```{code-cell} python
:tags: [hide-input]

path1, path2 = fast[0][:, 0], fast[1][:, 0]
keep = (path1 < 5.6) & (path2 < 5.6)
path1, path2 = path1[keep], path2[keep]
time = np.arange(len(path1)) * 4 * 4.0 * FS       # stored points are 4 steps of 4 atomic units apart
every = 3                                         # one frame for every third stored point

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7, 3.2), gridspec_kw={"width_ratios": [1, 1.1]})
fig.set_dpi(90)
ax.contour(R1, R2, Z, levels=np.arange(0, 3.01, 0.5), colors=GRAY, linewidths=0.5)
ax.plot(r_s, r_s, "x", color=CARDINAL, ms=8, mew=2)
trace, = ax.plot([], [], color=ORANGE, lw=1.6)
dot, = ax.plot([], [], "o", color=ORANGE, ms=7)
ax.set_xlabel("$r_1$, A to B ($a_0$)")
ax.set_ylabel("$r_2$, B to C ($a_0$)")
ax.set_xlim(0.9, 5.5)
ax.set_ylim(0.9, 5.5)
ax.set_aspect("equal")
atoms, = ax2.plot([], [], "o", color=TEAL, ms=20)
labels = [ax2.text(0, 0.35, s, ha="center", fontsize=12) for s in "ABC"]
clock = ax2.text(0, -0.7, "", ha="center", color=GRAY)
ax2.set_xlim(-6, 6)
ax2.set_ylim(-1, 1)
ax2.axis("off")
plt.tight_layout()

def draw(frame):
    k = frame * every
    center = (path2[k] - path1[k]) / 3                    # keep the center of mass in the middle of the panel
    xs = np.array([-path1[k], 0.0, path2[k]]) - center
    trace.set_data(path1[:k + 1], path2[:k + 1])
    dot.set_data([path1[k]], [path2[k]])
    atoms.set_data(xs, [0, 0, 0])
    for label, x_atom in zip(labels, xs):
        label.set_x(x_atom)
    clock.set_text(f"{time[k]:.0f} fs")
    return trace, dot, atoms

ani = FuncAnimation(fig, draw, frames=len(path1) // every, interval=120)
plt.close(fig)
HTML(ani.to_jshtml())
```

One collision proves little: the outcome depends on where the vibration happens to be when the atom arrives. So run forty collisions at each energy, with forty phases, and count:

```{code-cell} python
energies = np.arange(0.05, 1.21, 0.05)            # eV
phases = np.arange(40) / 40
all1, all2 = collide(energies[:, None], phases[None, :])
probability = (all1[-1] < all2[-1]).mean(axis=1)      # fraction of the forty that end with A-B as the molecule

threshold = energies[np.argmax(probability > 0)]
print(f"960 collisions; the first reactions appear at a collision energy of {threshold:.2f} eV")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(energies, probability, "o-", color=ORANGE)
ax.axvline(barrier * EV, color=CARDINAL, ls="--", lw=1.2)
ax.text(barrier * EV + 0.02, 0.05, "barrier", color=CARDINAL)
ax.set_xlabel("collision energy (eV)")
ax.set_ylabel("reaction probability")
ax.set_ylim(-0.03, 1.05)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **A sharp threshold**, as expected of classical particles: below it, no collision reacts.
- **The threshold lies below the barrier.** The molecule arrives with 0.27 eV of zero-point energy. At the pass the valley is wider and the vibration across it softer, so part of that energy is set free and helps the system over.
- **Above the threshold the probability falls again.** A fast atom runs up the far wall of the corner and bounces back the way it came.
- **Real nuclei are quantum particles.** The measured threshold is not sharp: light atoms tunnel through the barrier at energies where every classical trajectory turns back ([Lecture 3.4](../ch03/03-tunneling-and-finite-square-well.md)).

## Experiment 3: the rate constant

Trajectories give probabilities one collision at a time. Transition-state theory, due to Eyring and to Evans and Polanyi (1935), goes straight to the rate constant. It needs the surface at two places only, the reactants and the saddle point:

$$k(T) = 2\,\frac{k_BT}{h}\;\frac{q^\ddagger}{q_{\text{H}}\,q_{\text{H}_2}}\;e^{-E_0/k_BT}$$

- $q$ counts the states that are thermally within reach: of the reactants below, of the system at the saddle point above.
- $E_0$ is the barrier measured between zero-point levels.
- The factor 2: the atom can attack either end of the molecule.

Each $q$ is a product over the model systems of Chapter 4:

| motion | model | states within reach |
|---|---|---|
| translation | particle in a box | $(2\pi m k_BT/h^2)^{3/2}$ per unit volume |
| rotation of a linear molecule | rigid rotor | $k_BT/B$, with $B = \hbar^2/2I$ |
| each vibration | harmonic oscillator | $1/(1 - e^{-\hbar\omega/k_BT})$ |

The saddle point needs its own vibrations. Along the line there are two: the symmetric stretch, and the motion over the pass, where the surface curves downward and $\omega^2$ comes out negative. The method is the normal mode analysis of [Lecture 4.3](../ch04/03-molecular-vibrations.md).

```{code-cell} python
# second derivatives at the saddle, in r1 and r2, then for the positions of A, B, C
K_r = np.array([[pes(r_s, r_s, dx=2), pes(r_s, r_s, dx=1, dy=1)],
                [pes(r_s, r_s, dx=1, dy=1), pes(r_s, r_s, dy=2)]])
to_r = np.array([[-1, 1, 0], [0, -1, 1]])                 # r1 = x_B - x_A, r2 = x_C - x_B
omega2 = np.linalg.eigvalsh(to_r.T @ K_r @ to_r / m)      # equal masses: mass weighting is a division by m
omega_stretch, omega_pass = np.sqrt(omega2[2]), np.sqrt(-omega2[0])

# the bend: move the middle atom off the line and see how much the energy rises
d = 0.05
k_bend = 2 * (h3(r_s, r_s, bend=d) - h3(r_s, r_s)) / d**2
omega_bend = np.sqrt(1.5 * k_bend / m)

print(f"at the saddle: symmetric stretch {omega_stretch * CM:.0f} cm^-1, bend {omega_bend * CM:.0f} cm^-1 (two of them)")
print(f"over the pass: {omega_pass * CM:.0f}i cm^-1, an imaginary frequency")
```

```{code-cell} python
kB = 3.166811e-6                                  # Boltzmann constant in hartree per kelvin
E0 = barrier + (omega_stretch + 2 * omega_bend) / 2 - omega / 2       # barrier between zero-point levels

def rate(T):
    """Transition-state rate constant of H + H2 in cm^3 per molecule per second, and the tunneling factor."""
    kT = kB * T
    q_vib = lambda w: 1 / (1 - np.exp(-w / kT))
    q_trans = ((2 * m / 3) * kT / (2 * np.pi))**1.5        # relative motion of H and H2, per bohr^3 (hbar = 1)
    q_rot_saddle = 2 * (2 * m * r_s**2) * kT               # kT/B with B = 1/2I
    q_rot_H2 = 2 * (m / 2 * r_e**2) * kT
    k = 2 * kT / (2 * np.pi) * q_rot_saddle * q_vib(omega_stretch) * q_vib(omega_bend)**2 \
        / (q_trans * q_rot_H2 * q_vib(omega)) * np.exp(-E0 / kT)
    tunneling = 1 + (omega_pass / kT)**2 / 24              # Wigner's correction
    return k * 0.529177e-8**3 / 2.418884e-17, tunneling

print(f"barrier between zero-point levels: {E0 * KCAL:.2f} kcal/mol\n")
print("  T (K)    k (cm^3/s)   tunneling factor")
for T in (300, 400, 600, 1000):
    k, tunneling = rate(T)
    print(f"{T:6d} {k:13.2e} {tunneling:12.2f}")
```

```{code-cell} python
:tags: [hide-input]

T = np.linspace(250, 1500, 200)
k, tunneling = rate(T)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.semilogy(1000 / T, k, color=ORANGE, lw=2, label="transition-state theory")
ax.semilogy(1000 / T, k * tunneling, color=PURPLE, lw=2, ls="--", label="with tunneling factor")
ax.set_xlabel("1000 / T (K$^{-1}$)")
ax.set_ylabel("k (cm$^3$ s$^{-1}$)")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **A straight line on this plot** is the Arrhenius law. Its slope is set by $E_0$.
- **Zero-point energy changes the barrier.** The reactant has one vibration, the saddle point three softer ones. Here the two sides nearly cancel, and $E_0$ is 0.7 kcal/mol below the bare barrier.
- **The rate rises nearly three-thousand-fold** from 300 K to 600 K. With a barrier of $16\,k_BT$ at room temperature, about one collision in ten million has enough energy.
- **Tunneling**: Wigner's factor $1 + \frac{1}{24}(\hbar\omega^\ddagger/k_BT)^2$ is the first quantum correction for motion over the pass. It is near 1 at 1000 K and near 3 at 300 K, where it is no longer a small correction. Hydrogen is the lightest atom, and at room temperature much of this reaction goes through the barrier.
- **The barrier must be very accurate.** The 0.6 kcal/mol between this surface and the best one is $1\,k_BT$ at 300 K, a factor of almost 3 in the rate. It took until 2003 for theory and experiment to agree on this rate constant over a wide range of temperature [@mielke2003].

The first surface for this reaction was not computed at all: Eyring and Polanyi drew it in 1931 from one formula and the spectrum of H$_2$. The lab [The First Potential Energy Surface](19-demo-leps-surface.md) recreates it and uses it to see where the energy of a reaction goes.

## Your turn

1. **A bigger basis.** The barrier needs only three energies: `h3(r_s, r_s)`, and H + H$_2$ far apart, `h3(r_max, r_e)`. Change the basis in `h3` to `"cc-pvtz"` and compute the barrier again (do not rebuild the whole surface). Does it move toward 9.61 kcal/mol?
2. **A vibrating molecule.** `collide` takes `quanta=1`, which gives the molecule the energy $\frac{3}{2}\hbar\omega$. Recompute the reaction probability. By how much does the threshold drop? Compare with the 0.54 eV of vibrational energy that was added. Is vibration as useful as speed for crossing this barrier?
3. **The phase matters.** At a collision energy just above the threshold, list which of the forty phases react. Draw a reactive and an unreactive path at the same energy.
4. **Deuterium.** For D + D$_2$ every mass doubles: $m \to 2m$, and each frequency falls by $\sqrt{2}$. Recompute $E_0$ and the rate constant at 300 K. Which factor in the formula changes most? This is a kinetic isotope effect (Lecture 4.2, Problem 4).
5. **Against experiment.** Look up a measured rate constant of H + H$_2$ at one temperature (for instance in the NIST Chemical Kinetics Database). Rescale your rate to the accurate barrier with the factor $e^{\Delta E/k_BT}$ and compare.
