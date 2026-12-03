---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: Spectra from First Principles

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-spectra.ipynb)




```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import eigh, eigh_tridiagonal
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar
from pyscf import gto, scf, mp, cc

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
CM = 219474.63                                    # one hartree in cm^-1
A0 = 0.529177                                     # one bohr in angstrom
AMU = 1822.888                                    # one atomic mass unit in electron masses
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
```

:::{note} **What this lab does**

- Chapter 4 took the potential energy curve of a molecule as given: a spring constant $k$, a bond length $R_e$, a Morse well. [Lecture 7.3](../ch07/03-chemical-bond.md) said where the curve comes from: it is the energy of the electrons, computed with the nuclei held still.
- This lab closes the loop. The electrons are solved with [PySCF](https://pyscf.org/), the nuclei are then solved on the grid of [Lecture 3.5](../ch03/04-operators.md), and the result is a spectrum with no measured input except the masses.
- **Experiment 1**: the infrared spectrum of HCl, line by line, and DCl from the same curve.
- **Experiment 2**: the normal modes of CO$_2$, and which of them absorb.
- **Experiment 3**: the inversion of ammonia, a tunneling splitting from first principles.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. The three experiments take about ten seconds each on a laptop and somewhat longer in Colab.

## Experiment 1: the infrared spectrum of HCl

### The curve

One calculation of the electrons for each bond length $R$. The method is coupled cluster, `CCSD(T)`, which recovers most of the correlation energy that Hartree-Fock leaves out ([Atoms with Hartree-Fock](11-demo-hartree-fock.md), Experiment 2).

```{code-cell} python
def hcl(R):
    """Energy of HCl (hartree) at bond length R (angstrom)."""
    mol = gto.M(atom=f"H 0 0 0; Cl 0 0 {R}", basis="cc-pvtz", verbose=0)
    mycc = cc.CCSD(scf.RHF(mol).run()).run()
    return mycc.e_tot + mycc.ccsd_t()

R = np.concatenate([np.arange(0.85, 1.75, 0.075), np.arange(1.8, 3.21, 0.2)])   # angstrom, dense near the minimum
E = np.array([hcl(R_k) for R_k in R])
curve = CubicSpline(R / A0, E)                    # a smooth E(R), in atomic units
```

### The nuclei on a grid

The two nuclei move in this curve like one particle of reduced mass $\mu$. Its Schrödinger equation is the tridiagonal matrix of Lecture 3.5: diagonal $\hbar^2/\mu\,\Delta r^2 + V_j$, off-diagonal $-\hbar^2/2\mu\,\Delta r^2$.

```{code-cell} python
r = np.linspace(0.85, 3.0, 3000) / A0             # the grid, in bohr
dr = r[1] - r[0]
V = curve(r)

def vibrate(mu, n=4):
    """Lowest n vibrational levels (hartree) and states of a particle of mass mu in the curve V."""
    return eigh_tridiagonal(1 / (mu * dr**2) + V, -np.ones(len(r) - 1) / (2 * mu * dr**2),
                            select="i", select_range=(0, n - 1))

mu = 1.00783 * 34.96885 / (1.00783 + 34.96885) * AMU      # H and 35Cl
levels, states = vibrate(mu)

R_e = r[np.argmin(V)]
B_e = CM / (2 * mu * R_e**2)                      # rotational constant, Lecture 4.5
G = (levels - levels[0]) * CM                     # cm^-1 above v = 0
x_e = (2 * G[1] - G[2]) / 2                       # anharmonicity nu_e x_e, from two lines (Lecture 4.3)
nu_e = G[1] + 2 * x_e

print("                          computed   measured")
print(f"bond length R_e (pm)      {R_e * A0 * 100:8.1f} {127.5:10.1f}")
print(f"B_e (cm^-1)               {B_e:8.2f} {10.59:10.2f}")
print(f"fundamental 0 -> 1        {G[1]:8.0f} {2886:10d}")
print(f"overtone 0 -> 2           {G[2]:8.0f} {5668:10d}")
print(f"nu_e                      {nu_e:8.0f} {2990:10d}")
print(f"nu_e x_e                  {x_e:8.1f} {52.0:10.1f}")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 4))
show = r * A0 < 2.3
ax.plot(r[show] * A0, (V[show] - V.min()) * EV, color="k", lw=2)
ax.plot(R, (E - V.min()) * EV, "o", color="k", ms=4)
for v in range(4):
    level = (levels[v] - V.min()) * EV
    inside = (V - V.min()) * EV < level
    ax.plot(r[inside] * A0, np.full(inside.sum(), level), color=GRAY, lw=1)
    ax.plot(r[show] * A0, level + 0.3 * states[show, v]**2 / (states**2).max(), color=TEAL, lw=1.5)
    ax.text(2.28, level + 0.03, f"v = {v}", ha="right", va="bottom", fontsize=9)
ax.set_xlim(0.8, 2.3)
ax.set_ylim(0, 3)
ax.set_xlabel("R (Å)")
ax.set_ylabel("energy (eV)")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Every number of Lectures 4.3 and 4.5 comes out**, within half a percent, from the masses of two nuclei and the charge of 18 electrons.
- **The gaps shrink** going up the ladder: the computed curve is softer on the outside than a parabola, as the Morse well was.
- The dots are the twenty calculations. The curve between them is a spline.

### Line by line

A vibrating molecule is longer on average than a still one, more so in $v = 1$. Each vibrational state has its own rotational constant, the average of $\hbar^2/2\mu R^2$ over that state:

```{code-cell} python
B = [np.sum(states[:, v]**2 / (2 * mu * r**2)) * CM for v in (0, 1)]
print(f"B_0 = {B[0]:.3f} cm^-1 (measured 10.440),   B_1 = {B[1]:.3f} cm^-1 (measured 10.137)")

J = np.arange(0, 12)
R_branch = G[1] + (B[1] + B[0]) * (J + 1) + (B[1] - B[0]) * (J + 1)**2      # J -> J + 1
P_branch = G[1] - (B[1] + B[0]) * J[1:] + (B[1] - B[0]) * J[1:]**2          # J -> J - 1
print(f"R(0) = {R_branch[0]:.1f} cm^-1 (measured 2906.2),   P(1) = {P_branch[0]:.1f} cm^-1 (measured 2865.1)")
```

```{code-cell} python
:tags: [hide-input]

kT = 300 * 0.695035                                # k_B T at 300 K in cm^-1
weight = lambda J: np.exp(-B[0] * J * (J + 1) / kT)
fig, ax = plt.subplots(figsize=(7.4, 3))
ax.vlines(R_branch, 0, (J + 1) * weight(J), color=ORANGE, lw=2, label="R branch")
ax.vlines(P_branch, 0, J[1:] * weight(J[1:]), color=TEAL, lw=2, label="P branch")
ax.set_xlim(G[1] + 290, G[1] - 290)
ax.set_xlabel("wavenumber (cm$^{-1}$)")
ax.set_ylabel("line strength at 300 K")
ax.set_yticks([])
ax.legend(frameon=False)
ax.spines[["top", "right", "left"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The band of Lecture 4.5**: two branches, a gap at the band origin, lines that crowd together on the R side and spread on the P side because $B_1 < B_0$.
- The whole band sits 10 cm$^{-1}$ too high. That is the error left in the electronic calculation, 0.3%.

### One curve, two molecules

Deuterium has the same charge as hydrogen, so DCl has the same electrons and the same curve. Only the mass on the grid changes:

```{code-cell} python
mu_D = 2.01410 * 34.96885 / (2.01410 + 34.96885) * AMU
levels_D, states_D = vibrate(mu_D)
B0_D = np.sum(states_D[:, 0]**2 / (2 * mu_D * r**2)) * CM
print(f"DCl fundamental {(levels_D[1] - levels_D[0]) * CM:.0f} cm^-1 (measured 2091),   B_0 = {B0_D:.3f} cm^-1 (measured 5.392)")
```

## Experiment 2: the normal modes of CO$_2$

[Lecture 4.3](../ch04/03-molecular-vibrations.md) found normal modes in four steps: the matrix of second derivatives $\mathbf{K}$, mass weighting $F_{ij} = K_{ij}/\sqrt{m_im_j}$, the eigenvalue problem $\mathbf{F}\mathbf{u} = \omega^2\mathbf{u}$, and one independent oscillator per eigenvector. There, $\mathbf{K}$ was one spring per bond. Here it is computed.

```{code-cell} python
def co2(R):
    return gto.M(atom=[("O", (0, 0, -R)), ("C", (0, 0, 0)), ("O", (0, 0, R))], basis="6-31g*", verbose=0)

R_co = minimize_scalar(lambda R: scf.RHF(co2(R)).run().e_tot, bounds=(1.05, 1.25), method="bounded").x
mol = co2(R_co)                                   # the molecule at the bottom of its well
mf = scf.RHF(mol).run(conv_tol=1e-11)

K = mf.Hessian().kernel()                         # second derivatives: atom, atom, xyz, xyz
K = K.transpose(0, 2, 1, 3).reshape(9, 9)         # the 9 x 9 force-constant matrix
masses = np.repeat([15.9949, 12.0, 15.9949], 3) * AMU
F = K / np.sqrt(np.outer(masses, masses))         # mass weighting
omega2, U = eigh(F)                               # F u = omega^2 u
wavenumbers = np.sign(omega2) * np.sqrt(np.abs(omega2)) * CM

print(f"C=O bond length {R_co:.3f} angstrom (measured 1.160)")
print("nine eigenvalues, as wavenumbers:", np.round(wavenumbers).astype(int))
```

- **Five of the nine are zero** (to within the accuracy of the calculation): three ways to move the whole molecule and two ways to turn it cost no energy. A linear molecule of 3 atoms has $9 - 5 = 4$ vibrations (Lecture 4.1).
- **Four vibrations**: a degenerate pair, and two more.

Which is which, and which absorb light? A mode absorbs in the infrared only if the dipole moment changes along it (Lecture 4.3). Push the atoms a little along each eigenvector and compute the dipole:

```{code-cell} python
x0 = mol.atom_coords()                            # positions in bohr

def dipole(x):
    moved = mol.copy()
    moved.set_geom_(x, unit="Bohr")
    return scf.RHF(moved).run().dip_moment(verbose=0)         # debye

measured = [667, 667, 1388, 2349]
shapes = []
print("computed   measured   dipole change   (cm^-1, debye per bohr)")
for k, nu_meas in zip(range(5, 9), measured):
    step = (U[:, k] / np.sqrt(masses)).reshape(3, 3)          # back from mass-weighted to real displacements
    step /= np.abs(step).max()
    slope = np.linalg.norm(dipole(x0 + 0.02 * step) - dipole(x0 - 0.02 * step)) / 0.04
    shapes.append(step)
    print(f"{wavenumbers[k]:8.0f} {nu_meas:10d} {slope:12.2f}      {'absorbs' if slope > 0.1 else 'silent'}")
```

```{code-cell} python
:tags: [hide-input]

fig, axes = plt.subplots(1, 3, figsize=(8.4, 2.2))
names = ["bend (two of them)", "symmetric stretch", "antisymmetric stretch"]
z = x0[:, 2] * A0
for ax, k, name in zip(axes, (0, 2, 3), names):
    step = shapes[k]
    across = step[1, :2] / np.linalg.norm(step[1, :2]) if np.linalg.norm(step[1, :2]) > 1e-6 else np.array([1.0, 0.0])
    for z_atom, d, color in zip(z, step, (CARDINAL, GRAY, CARDINAL)):
        ax.plot(z_atom, 0, "o", color=color, ms=9, zorder=3)
        ax.annotate("", xy=(z_atom + 0.8 * d[2], 0.8 * d[:2] @ across), xytext=(z_atom, 0),
                    arrowprops=dict(arrowstyle="-|>", color="k", lw=1.8, mutation_scale=13), zorder=4)
    ax.plot(z, [0, 0, 0], color="k", lw=1, zorder=1)
    ax.set_title(f"{name}\n{wavenumbers[5 + k]:.0f} cm$^{{-1}}$", fontsize=9)
    ax.set_xlim(-2, 2)
    ax.set_ylim(-0.9, 0.9)
    ax.set_aspect("equal")
    ax.axis("off")
plt.tight_layout()
plt.show()
```

- **The symmetric stretch is silent**: the two oxygens move out together and the dipole stays zero. It is the mode missing from the infrared spectrum of CO$_2$.
- **The stretch ratio** is 1.71, against 1.69 measured. One spring per bond gave 1.91 in Lecture 4.3: the full matrix $\mathbf{K}$ also knows that stretching one bond changes the stiffness of the other.
- **Every wavenumber is about 10% too high.** Hartree-Fock makes bonds too short and too stiff, the same error that kept H$_2$ from dissociating in [From a Bond to a Molecule](13-demo-bonds-and-molecules.md).

## Experiment 3: the inversion of ammonia

Ammonia is a pyramid, and the nitrogen can sit on either side of the plane of the three hydrogens: a double well. [Lecture 3.4](../ch03/03-tunneling-and-finite-square-well.md) said that the nitrogen tunnels through the barrier and that each level splits in two. Here is the double well, computed.

The coordinate is the height $h$ of the nitrogen above the plane of the hydrogens. At each height the N-H bond length is allowed to relax (three lengths, and a parabola through them). The method is MP2.

```{code-cell} python
def nh3(h, bond):
    """Energy of ammonia (hartree): N at height h above the H3 plane, N-H bond length `bond` (angstrom)."""
    rho = np.sqrt(bond**2 - h**2)                 # distance of each H from the axis
    atoms = [("N", (0, 0, h))] + [("H", (rho * np.cos(a), rho * np.sin(a), 0)) for a in (0, 2 * np.pi / 3, 4 * np.pi / 3)]
    mf = scf.RHF(gto.M(atom=atoms, basis="cc-pvtz", verbose=0)).run()
    return mp.MP2(mf).run().e_tot

heights = np.linspace(0, 0.64, 9)                 # angstrom
bonds = np.array([0.985, 1.005, 1.025])
E_h = []
for h in heights:
    a, b, c = np.polyfit(bonds, [nh3(h, bond) for bond in bonds], 2)
    E_h.append(c - b**2 / (4 * a))                # the minimum of the parabola
E_h = np.array(E_h)

# the well is symmetric: mirror the points to negative heights
well = CubicSpline(np.concatenate([-heights[:0:-1], heights]) / A0, np.concatenate([E_h[:0:-1], E_h]))
```

```{code-cell} python
x = np.linspace(-0.64, 0.64, 2400) / A0           # the grid, in bohr
dx = x[1] - x[0]
W = well(x) - well(x).min()

mu_N = 3 * 1.00783 * 14.00307 / (3 * 1.00783 + 14.00307) * AMU      # N moving against three H
levels_N, psi = eigh_tridiagonal(1 / (mu_N * dx**2) + W, -np.ones(len(x) - 1) / (2 * mu_N * dx**2),
                                 select="i", select_range=(0, 3))
umbrella = (levels_N - levels_N[0]) * CM          # cm^-1 above the lowest level

print(f"height of N at the minimum  {abs(x[np.argmin(W)]) * A0:.2f} angstrom   (measured 0.38)")
print(f"barrier                     {well(0.0) * CM - well(x).min() * CM:.0f} cm^-1        (measured about 2020)")
print(f"four lowest levels          {np.round(umbrella, 2)} cm^-1   (measured 0, 0.79, 932, 968)")
print(f"splitting of the lowest pair {umbrella[1]:.2f} cm^-1: the nitrogen crosses and returns every {33.356 / umbrella[1]:.0f} ps")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(x * A0, W * CM, color="k", lw=2)
for k, color in enumerate((TEAL, ORANGE, TEAL, ORANGE)):
    level = levels_N[k] * CM                      # above the bottom of the well
    ax.plot(x * A0, level + 260 * psi[:, k] / np.abs(psi).max(), color=color, lw=1.5)
    ax.axhline(level, color=GRAY, lw=0.6, zorder=0)
ax.set_ylim(0, 2600)
ax.set_xlabel("height of N above the H$_3$ plane (Å)")
ax.set_ylabel("energy (cm$^{-1}$)")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The levels come in pairs**: a state with no node at the barrier (teal) and one with a node there (orange), the two-level problem of [Lecture 6.1](../ch06/01-variational-method.md) with the two wells as the two states.
- **The lowest pair is split by about 1 cm$^{-1}$**, the next by about 60 cm$^{-1}$: higher states leak through the barrier far more easily.
- **The measured splitting is 0.79 cm$^{-1}$**, 24 GHz, the microwave transition of the first maser. A splitting depends exponentially on the barrier and on the mass, so reaching it within a factor of two from a one-dimensional model is a good result.

## Your turn

1. **Chlorine-37.** Lecture 4.5 showed that every line of HCl is double. Compute the fundamental of H$^{37}$Cl (mass 36.96590) from the same curve. The measured shift is 2.1 cm$^{-1}$.
2. **Hartree-Fock instead.** In `hcl`, return `scf.RHF(mol).run().e_tot` and rerun Experiment 1. How do the bond length and $\tilde{\nu}_e$ change? Is the pattern the one seen for CO$_2$?
3. **Water.** Adapt Experiment 2 to water (`"O 0 0 0.1173; H 0 0.7572 -0.4692; H 0 -0.7572 -0.4692"`, masses 15.9949 and 1.00783; skip the search for the bond length). How many eigenvalues are near zero now, and why? The measured fundamentals are 1595, 3657 and 3756 cm$^{-1}$. Which modes absorb?
4. **Heavy ammonia.** Replace the three hydrogens by deuterium in the reduced mass of Experiment 3 (mass 2.01410). The measured splitting of ND$_3$ is 0.053 cm$^{-1}$. Why does doubling one mass change the splitting more than tenfold?
5. **A warmer gas.** Redraw the HCl band at 100 K and at 1000 K. Which line is the strongest at each temperature? Compare with the formula for $J_{\max}$ in Lecture 4.5.
