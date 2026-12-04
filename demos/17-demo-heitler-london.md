---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Classic Recreated, the Heitler-London Bond

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-heitler-london.ipynb)




```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.special import expi
from scipy.linalg import eigh
from scipy.optimize import minimize, minimize_scalar
from pyscf import gto, scf, fci

plt.rcParams["figure.dpi"] = 150
EV, A0, CM = 27.2114, 0.529177, 219474.63         # hartree in eV, bohr in angstrom, hartree in cm^-1
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
SIGNS = LinearSegmentedColormap.from_list("signs", [ORANGE, "white", TEAL])    # less, equal, more
```

:::{note} **What this lab does**

- In 1927, one year after the Schrödinger equation, Walter Heitler and Fritz London asked it why two hydrogen atoms form a molecule [@heitler1927]. Their answer, a handful of integrals done by hand, was the first quantum mechanical account of the chemical bond.
- Here the same calculation takes a dozen lines of numpy. The integrals are closed formulas; [PySCF](https://pyscf.org/) checks them and supplies a near-exact curve to compare with.
- **Experiment 1**: the 1927 curves. Opposite spins bind, parallel spins repel.
- **Experiment 2**: where the electrons go, and why the singlet is the lower state here.
- **Experiment 3**: let the orbitals shrink (Wang, 1928).
- **Experiment 4**: valence bond against molecular orbitals, with the same two atomic orbitals.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. Everything is in atomic units (lengths in $a_0$, energies in $E_h$) and printed in eV.

## The wavefunction

Two hydrogen atoms far apart: electron 1 in the $1s$ orbital $a$ of nucleus A, electron 2 in the $1s$ orbital $b$ of nucleus B, wavefunction $a(1)\,b(2)$. But electrons are identical ([Lecture 7.1](../ch07/01-multi-electron-atoms.md)), so $b(1)\,a(2)$ is just as good, and the space part must be one of the two combinations

$$\Psi_\pm(1, 2) = a(1)\,b(2) \pm b(1)\,a(2)$$

with the orbitals of the free atoms, in atomic units,

$$a = \frac{1}{\sqrt{\pi}}\,e^{-r_A}, \qquad b = \frac{1}{\sqrt{\pi}}\,e^{-r_B}$$

- $\Psi_+$ is symmetric and goes with the **singlet** spin state (spins opposite).
- $\Psi_-$ is antisymmetric and goes with the **triplet** (spins parallel).
- There is **no adjustable parameter**: the orbitals are those of the free atoms.

The energy of each is the average of $\hat{H}$ ([Lecture 6.1](../ch06/01-variational-method.md)). Measured from two separate atoms it has only three ingredients:

$$E_\pm(R) = \frac{Q \pm X}{1 \pm S^2}$$

| symbol | name | what it is |
|---|---|---|
| $S$ | overlap | $\int a\,b\,d\tau$ |
| $Q$ | Coulomb part | the average of $\hat{H}$ in $a(1)\,b(2)$: two neutral atom clouds and two nuclei, as classical charges |
| $X$ | exchange part | the cross term $\langle a(1)\,b(2)|\hat{H}|b(1)\,a(2)\rangle$: it exists only because the electrons can trade places |

The exchange part contains the whole Hamiltonian, attraction to the nuclei included. It is not the exchange integral $K$ of Lecture 7.1, which holds the electron repulsion only. (Many books write $J$ and $K$ for $Q$ and $X$; this lab keeps those two letters for Lecture 7.1.)

## The integrals

Every integral over two $1s$ functions has a closed form. The hardest, the repulsion between the two overlap clouds $a\,b$, was worked out by Yoshikatsu Sugiura within months of the paper [@sugiura1927]; Heitler and London had only estimated it.

```{code-cell} python
GAMMA = 0.5772156649                               # Euler's constant

def integrals(R):
    """Integrals over two 1s orbitals exp(-r) on nuclei a distance R apart (atomic units)."""
    S = np.exp(-R) * (1 + R + R**2 / 3)                               # overlap
    t_aa = 0.5                                                        # kinetic energy, <a|T|a>
    t_ab = -S / 2 + (1 + R) * np.exp(-R)                              # <a|T|b>
    v_aa = -1 - (1 - (1 + R) * np.exp(-2 * R)) / R                    # attraction to both nuclei, <a|V|a>
    v_ab = -2 * (1 + R) * np.exp(-R)                                  # <a|V|b>
    aaaa = 5 / 8                                                      # repulsion: cloud a^2 with a^2
    aabb = 1 / R - np.exp(-2 * R) * (1 / R + 11 / 8 + 3 * R / 4 + R**2 / 6)                  # a^2 with b^2
    aaab = np.exp(-R) * (R + 1 / 8 + 5 / (16 * R)) - np.exp(-3 * R) * (1 / 8 + 5 / (16 * R))  # a^2 with ab
    S_minus = np.exp(R) * (1 - R + R**2 / 3)
    abab = (-np.exp(-2 * R) * (-25 / 8 + 23 * R / 4 + 3 * R**2 + R**3 / 3)                    # ab with ab (Sugiura)
            + 6 / R * (S**2 * (GAMMA + np.log(R)) + S_minus**2 * expi(-4 * R) - 2 * S * S_minus * expi(-2 * R))) / 5
    return S, t_aa, t_ab, v_aa, v_ab, aaaa, aabb, aaab, abab
```

A modern program computes the same numbers without any formula. PySCF builds each Slater orbital from six Gaussians and integrates:

```{code-cell} python
R = 1.4
six = gto.basis.load("sto-6g", "H")[0]             # six Gaussians fitted to exp(-1.24 r)
slater = [[0] + [[alpha / 1.24**2, c] for alpha, c in six[1:]]]      # stretched to exp(-r)
mol = gto.M(atom=[("H", (0, 0, 0)), ("H", (0, 0, R))], unit="Bohr", basis={"H": slater}, verbose=0)
repulsion = mol.intor("int2e")

print(f"overlap S:          formula {integrals(R)[0]:.4f}   PySCF {mol.intor('int1e_ovlp')[0, 1]:.4f}")
print(f"Sugiura's integral: formula {integrals(R)[8]:.4f}   PySCF {repulsion[0, 1, 0, 1]:.4f}")
```

One more function turns the integrals into $Q$, $X$ and the two energies. It takes an orbital exponent `zeta`, which stays at 1 (the free atom) until Experiment 3.

```{code-cell} python
def scaled(R, zeta=1.0):
    """The integrals for orbitals exp(-zeta r). Shrinking every length by zeta multiplies
    kinetic energies by zeta squared and all other energies by zeta."""
    S, t_aa, t_ab, v_aa, v_ab, aaaa, aabb, aaab, abab = integrals(zeta * R)
    h_aa = zeta**2 * t_aa + zeta * v_aa            # <a|h|a>: one electron, both nuclei
    h_ab = zeta**2 * t_ab + zeta * v_ab            # <a|h|b>
    return S, h_aa, h_ab, zeta * aaaa, zeta * aabb, zeta * aaab, zeta * abab

def heitler_london(R, zeta=1.0):
    """Coulomb part Q, exchange part X, singlet and triplet energy (hartree; two H atoms are zero)."""
    S, h_aa, h_ab, aaaa, aabb, aaab, abab = scaled(R, zeta)
    Q = 2 * h_aa + aabb + 1 / R + 1                # the + 1 removes the energy of two atoms, -1 hartree
    X = 2 * S * h_ab + abab + S**2 / R + S**2
    return Q, X, (Q + X) / (1 + S**2), (Q - X) / (1 - S**2)
```

## Experiment 1: the 1927 curves

```{code-cell} python
distances = np.linspace(0.7, 7, 127)
Q, X, singlet, triplet = heitler_london(distances)

best = minimize_scalar(lambda R: heitler_london(R)[2], bounds=(1, 3), method="bounded")
R_hl, D_hl = best.x, -best.fun
Q_e, X_e = heitler_london(R_hl)[:2]

print(f"Heitler-London: bond length {R_hl:.3f} a0 = {R_hl * A0:.3f} angstrom, bond energy {D_hl * EV:.2f} eV")
print(f"measured:       bond length 1.401 a0 = 0.741 angstrom, bond energy 4.75 eV")
print(f"at the minimum: Q = {Q_e * EV:.2f} eV, X = {X_e * EV:.2f} eV")
```

For comparison, the best that the Schrödinger equation can do in a large basis: full configuration interaction (`FCI`), every determinant the basis allows, for the singlet and for the triplet.

```{code-cell} python
E_atom = scf.UHF(gto.M(atom="H", basis="cc-pvtz", spin=1, verbose=0)).run().e_tot

def exact(R, spin=0):
    """Near-exact energy of H2 (hartree; two H atoms are zero). spin=2 is the triplet."""
    mol = gto.M(atom=[("H", (0, 0, 0)), ("H", (0, 0, R))], unit="Bohr", basis="cc-pvtz", spin=spin, verbose=0)
    start = scf.RHF(mol).run() if spin == 0 else scf.ROHF(mol).run()
    return fci.FCI(start).kernel()[0] - 2 * E_atom

coarse = np.concatenate([np.arange(0.7, 3.01, 0.1), [3.25, 3.5, 4, 4.5, 5, 6, 7]])
exact_singlet = np.array([exact(R) for R in coarse])
exact_triplet = np.array([exact(R, spin=2) for R in coarse])
print(f"near-exact: bond energy {-exact_singlet.min() * EV:.2f} eV at {coarse[np.argmin(exact_singlet)]:.1f} a0")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 4.0))
ax.axhline(0, color=GRAY, lw=0.6)
ax.plot(coarse, exact_singlet * EV, color="k", lw=1, ls="--", label="near-exact")
ax.plot(coarse, exact_triplet * EV, color="k", lw=1, ls="--")
ax.plot(distances, singlet * EV, color=PURPLE, lw=2.2, label="singlet, $(Q + X)/(1 + S^2)$")
ax.plot(distances, triplet * EV, color=ORANGE, lw=2.2, label="triplet, $(Q - X)/(1 - S^2)$")
ax.plot(distances, Q * EV, color=GRAY, lw=1.6, label="Coulomb part $Q$ alone")
ax.plot(R_hl, -D_hl * EV, "o", color=CARDINAL)
ax.set_xlabel("distance between the nuclei, $R$ ($a_0$)")
ax.set_ylabel("energy (eV)")
ax.set_xlim(0.7, 6)
ax.set_ylim(-5.2, 6)
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Opposite spins bind.** The singlet curve has a minimum of 3.16 eV at 0.87 Å. Measured: 4.75 eV at 0.74 Å. Two-thirds of the bond, from a wavefunction with nothing to adjust.
- **Parallel spins repel** at every distance. Two hydrogen atoms that meet with parallel spins bounce apart.
- **Classical charges do not make the bond.** The gray curve, $Q$ alone, is what two neutral atom clouds would do: 0.46 eV at the minimum, one-seventh of the total. The other six-sevenths is $X$.
- **The bond is an exchange effect**: it comes from the cross term between $a(1)\,b(2)$ and $b(1)\,a(2)$, the same kind of term that separated singlet from triplet in helium (Lecture 7.1).

## Experiment 2: where the electrons go

Integrate $|\Psi_\pm|^2$ over the position of one electron and what is left is the electron density:

$$\rho_\pm(\vec{r}) = \frac{a^2 + b^2 \pm 2S\,a\,b}{1 \pm S^2}$$

```{code-cell} python
def densities(x, z, R):
    """Electron density of the singlet, the triplet and two separate atoms at the point (x, 0, z)."""
    a = np.exp(-np.sqrt(x**2 + (z + R / 2)**2)) / np.sqrt(np.pi)
    b = np.exp(-np.sqrt(x**2 + (z - R / 2)**2)) / np.sqrt(np.pi)
    S = integrals(R)[0]
    return (a**2 + b**2 + 2 * S * a * b) / (1 + S**2), (a**2 + b**2 - 2 * S * a * b) / (1 - S**2), a**2 + b**2

axis = np.linspace(-3.5, 3.5, 701)
rho_singlet, rho_triplet, rho_atoms = densities(0.0, axis, R_hl)
middle = len(axis) // 2
print(f"density midway between the nuclei: atoms {rho_atoms[middle]:.3f}, singlet {rho_singlet[middle]:.3f}, triplet {rho_triplet[middle]:.3f}")
```

```{code-cell} python
:tags: [hide-input]

side = np.linspace(-3.2, 3.2, 161)
Zg, Xg = np.meshgrid(side, side, indexing="ij")
map_singlet, map_triplet, map_atoms = densities(Xg, Zg, R_hl)

fig, axes = plt.subplots(1, 3, figsize=(8.4, 2.9), gridspec_kw={"width_ratios": [1.25, 1, 1]})
ax = axes[0]
ax.plot(axis, rho_atoms, color=GRAY, lw=1.5, label="two atoms")
ax.plot(axis, rho_singlet, color=PURPLE, lw=2, label="singlet")
ax.plot(axis, rho_triplet, color=ORANGE, lw=2, label="triplet")
ax.plot([-R_hl / 2, R_hl / 2], [0, 0], "o", color="k", ms=4)
ax.set_xlabel("along the bond ($a_0$)")
ax.set_ylabel("electron density")
ax.legend(frameon=False, fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
top = 0.045
for ax, change, name, color in ((axes[1], map_singlet - map_atoms, "singlet", PURPLE), (axes[2], map_triplet - map_atoms, "triplet", ORANGE)):
    ax.contourf(Zg, Xg, np.clip(change, -top, top), levels=np.linspace(-top, top, 16), cmap=SIGNS)
    ax.plot([-R_hl / 2, R_hl / 2], [0, 0], "o", color="k", ms=4)
    ax.text(-3.0, 2.6, name, color=color, fontsize=10)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
plt.tight_layout()
plt.show()
```

The two maps show the density of the molecule minus that of two untouched atoms: teal where there is more charge, orange where there is less.

- **The singlet moves charge into the bond.** Midway between the nuclei the density is 15% higher than for two atoms. That charge is attracted by both nuclei at once.
- **The triplet empties the bond.** The density in the middle falls by 40%, the charge piles up at and behind the nuclei, and the two nuclei repel each other with less between them.

Which sign of $X$ wins is decided by its pieces:

```{code-cell} python
S, h_aa, h_ab, aaaa, aabb, aaab, abab = scaled(R_hl)
print(f"overlap charge attracted to the nuclei: {2 * S * (h_ab + S / 2) * EV:7.2f} eV")
print(f"overlap charge repelling itself:        {abab * EV:7.2f} eV")
print(f"the nuclei repelling each other:        {S**2 / R_hl * EV:7.2f} eV")
print(f"exchange part X, the sum:               {X_e * EV:7.2f} eV")
```

- **$X$ is negative**: the attraction of the overlap charge $a\,b$ to the two nuclei outweighs both repulsions. So the symmetric combination, the singlet, lies lower.
- **In helium it was the other way round** (Lecture 7.1: the triplet lies lower). There the two orbitals sit on one nucleus and are orthogonal, the one-electron piece vanishes, and only the positive repulsion $K$ is left.
- **Hund's rule for atoms, pairing for bonds**: both follow from the same cross term. Its sign depends on whether the two orbitals overlap.

## Experiment 3: let the orbitals shrink

A hydrogen atom inside a molecule feels a second nucleus. In 1928 Shou Chin Wang gave the orbitals a variable exponent, $e^{-\zeta r}$, and minimized the energy over $\zeta$ at each distance [@wang1928]. This is the scale parameter of Lecture 6.1.

```{code-cell} python
def wang(R):
    """Best exponent and singlet energy at distance R."""
    best = minimize_scalar(lambda zeta: heitler_london(R, zeta)[2], bounds=(0.8, 2.0), method="bounded")
    return best.x, best.fun

wide = np.concatenate([np.linspace(0.08, 0.7, 12), distances])
zetas, E_wang = np.array([wang(R) for R in wide]).T

best = minimize_scalar(lambda R: wang(R)[1], bounds=(1, 3), method="bounded")
R_wang, D_wang, zeta_wang = best.x, -best.fun, wang(best.x)[0]
print(f"Wang: zeta = {zeta_wang:.3f}, bond length {R_wang:.3f} a0 = {R_wang * A0:.3f} angstrom, bond energy {D_wang * EV:.2f} eV")
```

```{code-cell} python
:tags: [hide-input]

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.4))
ax.axhline(0, color=GRAY, lw=0.6)
ax.plot(coarse, exact_singlet * EV, color="k", lw=1, ls="--", label="near-exact")
ax.plot(distances, singlet * EV, color=PURPLE, lw=1.5, alpha=0.45, label=r"$\zeta = 1$")
ax.plot(wide, E_wang * EV, color=PURPLE, lw=2.2, label=r"best $\zeta$")
ax.plot(R_wang, -D_wang * EV, "o", color=CARDINAL)
ax.set_xlabel("$R$ ($a_0$)")
ax.set_ylabel("singlet energy (eV)")
ax.set_xlim(0.7, 5)
ax.set_ylim(-5.2, 1)
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
ax2.plot(wide, zetas, color=TEAL, lw=2.2)
ax2.axhline(1, color=GRAY, lw=0.8, ls=":")
ax2.axhline(27 / 16, color=GRAY, lw=0.8, ls=":")
ax2.text(6.9, 1.03, "free atom, 1", color=GRAY, ha="right", fontsize=9)
ax2.text(6.9, 27 / 16 - 0.06, "helium, 27/16", color=GRAY, ha="right", fontsize=9)
ax2.plot(R_wang, zeta_wang, "o", color=CARDINAL)
ax2.set_xlabel("$R$ ($a_0$)")
ax2.set_ylabel(r"best exponent $\zeta$")
ax2.set_xlim(0, 7)
ax2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The orbitals contract** by a sixth ($\zeta = 1.17$) at the bond length. The bond energy rises from 3.16 to 3.78 eV and the bond length, 0.75 Å, is now within 1% of the measured 0.74 Å.
- **Far apart**, $\zeta = 1$: free atoms.
- **Pushed together**, $\zeta \to 27/16$. When the two nuclei merge the molecule becomes a helium atom, both orbitals become the same $1s$ function, and $27/16$ is the screened charge found for helium in Lecture 6.1.
- **One parameter, the right one**: letting the size adjust did more than any extra term would have. Contraction raises the kinetic energy and lowers the potential energy by more.

## Experiment 4: valence bond against molecular orbitals

[Lecture 7.3](../ch07/03-chemical-bond.md) built H$_2$ differently: both electrons in the molecular orbital $\sigma = a + b$. Multiply it out:

$$\sigma(1)\,\sigma(2) = \underbrace{a(1)\,b(2) + b(1)\,a(2)}_{\text{covalent: one electron on each atom}} + \underbrace{a(1)\,a(2) + b(1)\,b(2)}_{\text{ionic: both on one atom}}$$

- **Heitler and London** (valence bond): the covalent part only.
- **Molecular orbitals**: covalent and ionic in equal amounts, at every distance.
- **Neither has to be right.** Take $\Psi = \Psi_\text{cov} + \lambda\,\Psi_\text{ion}$ and let the variational method choose $\lambda$: a two-function problem $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$ (Lecture 6.1), solved by Sidney Weinbaum in 1933 [@weinbaum1933].

All three use the same integrals:

```{code-cell} python
def three_functions(R, zeta=1.0):
    """Energies of the covalent, the molecular-orbital and the best mixed function
    (hartree; two H atoms are zero), and the ionic share lambda of the mixture."""
    S, h_aa, h_ab, aaaa, aabb, aaab, abab = scaled(R, zeta)
    direct, cross = 2 * h_aa + aabb, 2 * S * h_ab + abab
    H = np.array([[2 * (direct + cross), 4 * (S * h_aa + h_ab + aaab)],          # rows and columns:
                  [4 * (S * h_aa + h_ab + aaab), 2 * (2 * h_aa + aaaa + cross)]])  # covalent, ionic
    O = np.array([[2 * (1 + S**2), 4 * S], [4 * S, 2 * (1 + S**2)]])             # their overlap matrix
    shift = 1 / R + 1                                                            # nuclei; two atoms are zero
    E, c = eigh(H, O)
    return H[0, 0] / O[0, 0] + shift, H.sum() / O.sum() + shift, E[0] + shift, c[1, 0] / c[0, 0]

covalent, orbital, mixed, share = np.array([three_functions(R) for R in distances]).T
```

```{code-cell} python
:tags: [hide-input]

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.5))
ax.axhline(0, color=GRAY, lw=0.6)
ax.plot(coarse, exact_singlet * EV, color="k", lw=1, ls="--", label="near-exact")
ax.plot(distances, orbital * EV, color=ORANGE, lw=2, label="molecular orbital")
ax.plot(distances, covalent * EV, color=PURPLE, lw=2, label="covalent (Heitler-London)")
ax.plot(distances, mixed * EV, color=TEAL, lw=2, label="best mixture")
ax.set_xlabel("$R$ ($a_0$)")
ax.set_ylabel("energy (eV)")
ax.set_xlim(0.7, 7)
ax.set_ylim(-5.2, 7)
ax.legend(frameon=False, fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
ax2.plot(distances, share, color=TEAL, lw=2.2)
ax2.axhline(1, color=ORANGE, lw=1.5)
ax2.axhline(0, color=PURPLE, lw=1.5)
ax2.text(6.9, 0.95, "molecular orbital", color=ORANGE, ha="right", va="top", fontsize=9)
ax2.text(6.9, 0.03, "covalent", color=PURPLE, ha="right", fontsize=9)
ax2.set_xlabel("$R$ ($a_0$)")
ax2.set_ylabel(r"ionic share $\lambda$")
ax2.set_xlim(0.7, 7)
ax2.set_ylim(-0.08, 1.08)
ax2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Near the bond length** the three curves lie close together, the mixture lowest. The best ionic share is about 0.16: mostly covalent, a little ionic.
- **Pulled apart**, the molecular orbital curve climbs past 6 eV above two atoms. It still puts both electrons on one atom half the time, H$^+$ and H$^-$, and that costs energy at any distance. This is the failure of one determinant seen in Lecture 7.3 and in the lab [From a Bond to a Molecule](13-demo-bonds-and-molecules.md).
- **The mixture repairs it by itself**: $\lambda$ falls to zero as the atoms separate, and the best function becomes Heitler and London's.
- **One method, two starting points.** Valence bond theory starts covalent and adds ionic terms. Molecular orbital theory starts with equal amounts and removes some by mixing in a second configuration. Carried through, they are the same wavefunction.

Now let the exponent adjust in each of the three, and find the minimum of every curve:

```{code-cell} python
def lowest(which):
    """Minimum over R and zeta of one of the three functions (0 covalent, 1 molecular orbital, 2 mixture)."""
    best = minimize(lambda p: three_functions(*p)[which], [1.4, 1.15], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-10})
    return best.x[0] * A0, best.x[1], -best.fun * EV, three_functions(*best.x)[3]

print("function                         R (A)   zeta   bond energy (eV)   ionic share")
print(f"covalent, zeta = 1  (1927)       {R_hl * A0:.3f}   1.000   {D_hl * EV:.2f}               0")
for name, which in (("covalent           (Wang 1928)", 0), ("molecular orbital             ", 1), ("mixture        (Weinbaum 1933)", 2)):
    R_min, zeta, D, lam = lowest(which)
    print(f"{name}   {R_min:.3f}   {zeta:.3f}   {D:.2f}               {(0, 1, round(lam, 2))[which]}")
print("measured                         0.741           4.75")
```

- **Valence bond beats molecular orbitals** at this level, 3.78 against 3.49 eV, and the mixture reaches 4.03 eV, 85% of the bond.
- **The last 0.7 eV** does not come from more atomic orbitals of this kind. In 1933 James and Coolidge put the distance between the two electrons, $r_{12}$, into the wavefunction and came within a few hundredths of an eV of the measured energy [@james1933]. That idea was Hylleraas's, for helium: the lab [Hylleraas and the Helium Atom](18-demo-hylleraas-helium.md).
- **What London did next**: the same $Q$ and $X$, written for three atoms, gave the first potential energy surface of a chemical reaction. See [The First Potential Energy Surface](19-demo-leps-surface.md).

## Your turn

1. **The vibration.** Fit a parabola to the Heitler-London singlet curve near its minimum (`np.polyfit` on a few points of `heitler_london(R)[2]`) and turn its curvature $k$ into a wavenumber, $\tilde{\nu} = \sqrt{k/\mu}$ times `CM`, with $\mu$ = half the mass of a hydrogen atom, $0.5 \times 1.00783 \times 1822.89$ electron masses. Compare with the measured 4401 cm$^{-1}$. Repeat with Wang's curve.
2. **How far does the overlap reach?** Plot $S(R)$, $Q(R)$ and $X(R)$ on one figure. At what distance does $|X|$ fall below 0.01 eV? Compare $X$ with $S^2$: why is the exchange part short-ranged?
3. **Parallel spins, far apart.** Read the Heitler-London triplet and the near-exact one (`exact_triplet`) at 5 and 7 $a_0$. Both are still repulsive. The true triplet curve has a well of 0.0005 eV near 8 $a_0$, from an attraction that falls off as $1/R^6$. Which attraction is it, and why can a wavefunction built from two unchanged $1s$ orbitals never contain it? (Lecture 6.2, Problem 7.)
4. **The ionic share.** At what distance is $\lambda$ largest? Recompute `share` with `zeta=1.19` and explain why contracted orbitals favor ionic terms.
5. **The united atom.** Print `wang(R)` for $R$ = 0.5, 0.2, 0.1, 0.05 $a_0$ and the electronic energy, `wang(R)[1] - 1/R - 1`. Which atom, and which number from Lecture 6.1, do they approach?
