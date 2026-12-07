---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Classic Recreated, Extended Hückel Theory

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-extended-huckel.ipynb)








```{code-cell} python
import os, tempfile
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import eigh
from pyscf import gto, scf

plt.rcParams["figure.dpi"] = 150
KCAL = 23.0605                                    # one eV in kcal/mol
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
```

:::{note} **What this lab does**

- Hückel theory ([Lecture 7.4](../ch07/04-molecular-orbitals.md)) describes the $\pi$ electrons of a flat molecule with two numbers, $\alpha$ and $\beta$, and knows nothing of its shape. In 1963 Roald Hoffmann extended it to **every valence electron of any molecule in any geometry** [@hoffmann1963].
- The method is one matrix equation, $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$, solved once. Here it is written from scratch in fifteen lines of numpy. [PySCF](https://pyscf.org/) supplies only the overlap integrals.
- **Experiment 1**: methane. Four equal bonds, two ionization energies.
- **Experiment 2**: ethane. Why one end does not turn freely against the other.
- **Experiment 3**: water. Orbital energies against the bond angle, and why the molecule bends.
- **Experiment 4**: ethylene and benzene. The $\pi$ orbitals appear without being put in.
- **Where it fails**, and **your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. Every cell here runs in about a second.

## The method in three rules

1. **Basis functions**: the valence orbitals of each atom and nothing else. Hydrogen brings $1s$; carbon, nitrogen and oxygen bring $2s$ and three $2p$. Each is a Slater orbital $\propto r^{n-1}e^{-\zeta r}$ with a fixed exponent $\zeta$.
2. **Diagonal elements**: $H_{ii}$ is minus the measured energy needed to remove an electron from that orbital of the atom. This is Hückel's $\alpha$, with a different value for each kind of orbital.
3. **Off-diagonal elements**: proportional to the overlap of the two orbitals,

$$H_{ij} = K\,S_{ij}\,\frac{H_{ii} + H_{jj}}{2}, \qquad K = 1.75$$

This is Hückel's $\beta$. It is no longer a parameter: the overlap $S_{ij}$ is computed from the positions of the atoms, so **the geometry enters the theory**.

| orbital | $\zeta$ | $H_{ii}$ (eV) |
|---|---|---|
| H $1s$ | 1.300 | $-13.6$ |
| C $2s$, $2p$ | 1.625 | $-21.4$, $-11.4$ |
| N $2s$, $2p$ | 1.950 | $-26.0$, $-13.4$ |
| O $2s$, $2p$ | 2.275 | $-32.3$, $-14.8$ |

Then solve $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$ ([Lecture 6.1](../ch06/01-variational-method.md)), fill the orbitals from the bottom with two electrons each, and add up their energies. There is no repulsion between electrons and no self-consistent loop.

```{code-cell} python
ZETA = {"H": 1.3, "C": 1.625, "N": 1.950, "O": 2.275}        # Slater exponents
H_II = {"H": {"s": -13.6}, "C": {"s": -21.4, "p": -11.4},    # eV
        "N": {"s": -26.0, "p": -13.4}, "O": {"s": -32.3, "p": -14.8}}
VALENCE = {"H": 1, "C": 4, "N": 5, "O": 6}                   # valence electrons
STO_ZETA = {"H": 1.24, "C": 1.72, "N": 1.95, "O": 2.25}      # exponents STO-6G was made for

def slater_basis(symbol):
    """Valence Slater orbitals of an atom, each a sum of six Gaussians."""
    shells = gto.basis.load("sto-6g", symbol)
    if symbol != "H":
        shells = shells[1:]                       # leave out the 1s core
    scale = (ZETA[symbol] / STO_ZETA[symbol])**2  # resize to the exponent of rule 1
    return [[shell[0]] + [[a * scale, c] for a, c in shell[1:]] for shell in shells]

def eht(atoms, K=1.75):
    """Extended Hückel theory for a list of (symbol, (x, y, z)) in angstrom.
    Returns orbital energies (eV), coefficients, total energy (eV), the molecule."""
    symbols = {symbol for symbol, _ in atoms}
    mol = gto.M(atom=atoms, basis={s: slater_basis(s) for s in symbols}, verbose=0)
    S = mol.intor("int1e_ovlp")                   # overlap of every pair of functions
    labels = mol.ao_labels(fmt=False)             # (atom, symbol, "2p", "x") for each
    h = np.array([H_II[symbol][orbital[-1]] for _, symbol, orbital, _ in labels])
    H = K * S * (h[:, None] + h[None, :]) / 2     # rule 3
    np.fill_diagonal(H, h)                        # rule 2
    E, C = eigh(H, S)                             # H c = E S c
    pairs = sum(VALENCE[symbol] for symbol, _ in atoms) // 2
    return E, C, 2 * E[:pairs].sum(), mol
```

## Experiment 1: methane

```{code-cell} python
d = 1.09 / np.sqrt(3)                             # C-H bonds of 1.09 angstrom toward four corners of a cube
methane = [("C", (0, 0, 0))] + [("H", (d * a, d * b, d * c)) for a, b, c in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]

E, C, E_total, mol = eht(methane)
print("orbital energies (eV):", np.round(E, 2))
```

```{code-cell} python
:tags: [hide-input]

def rungs(ax, x, energies, color, width=0.5):
    """Draw levels at position x; equal energies sit side by side."""
    values, counts = np.unique(np.round(energies, 2), return_counts=True)
    for e, n in zip(values, counts):
        piece = width / n
        for k in range(n):
            left = x - width / 2 + k * piece
            ax.plot([left + 0.03, left + piece - 0.03], [e, e], color=color, lw=2.5, solid_capstyle="butt")

fig, ax = plt.subplots(figsize=(5.6, 3.8))
rungs(ax, 0, [-21.4, -11.4, -11.4, -11.4], GRAY)
rungs(ax, 2, [-13.6] * 4, GRAY)
rungs(ax, 1, E[:4], TEAL)
rungs(ax, 1, E[4:7], ORANGE)
for x, e in ((0, -21.4), (0, -11.4), (2, -13.6)):
    for target in np.unique(np.round(E[:7], 2)):
        ax.plot([x + (0.28 if x == 0 else -0.28), 1 + (-0.28 if x == 0 else 0.28)], [e, target], color=GRAY, lw=0.5, ls=":")
ax.set_xticks([0, 1, 2], ["C", "CH$_4$", "four H"])
ax.set_ylabel("orbital energy (eV)")
ax.set_ylim(-27, 8)
ax.spines[["top", "right", "bottom"]].set_visible(False)
ax.tick_params(bottom=False)
plt.tight_layout()
plt.show()
```

- **Eight basis functions give eight orbitals.** The four lowest hold the eight valence electrons (teal); the next three are empty (orange), and the highest is off the scale.
- **Four equal bonds, but two ionization energies**: one orbital at $-24.6$ eV and three at $-15.5$ eV. The photoelectron spectrum of methane has exactly two bands, at 23.0 and 14.4 eV.
- The lowest orbital is carbon $2s$ in phase with all four hydrogens. The other three use the three $2p$ orbitals. Four identical bond orbitals would give one band.

## Experiment 2: the barrier in ethane

The two methyl groups of ethane do not turn freely about the C-C bond. This barrier was the first result of Hoffmann's paper that no $\pi$ theory could give.

```{code-cell} python
def ethane(twist):
    """Ethane with one methyl group turned by `twist` degrees: 0 is eclipsed, 60 staggered."""
    r_cc, r_ch, tilt = 1.54, 1.10, np.deg2rad(109.5)
    atoms = [("C", (0, 0, -r_cc / 2)), ("C", (0, 0, r_cc / 2))]
    for k in range(3):
        a = 2 * np.pi * k / 3
        b = a + np.deg2rad(twist)
        atoms.append(("H", (r_ch * np.sin(tilt) * np.cos(a), r_ch * np.sin(tilt) * np.sin(a), -r_cc / 2 + r_ch * np.cos(tilt))))
        atoms.append(("H", (r_ch * np.sin(tilt) * np.cos(b), r_ch * np.sin(tilt) * np.sin(b), r_cc / 2 - r_ch * np.cos(tilt))))
    return atoms

twists = np.arange(0, 121, 10)
E_eht = np.array([eht(ethane(t))[2] for t in twists]) * KCAL
E_hf = np.array([scf.RHF(gto.M(atom=ethane(t), basis="6-31g*", verbose=0)).run().e_tot for t in twists]) * 627.5095

print(f"eclipsed minus staggered: extended Hückel {E_eht[0] - E_eht[6]:.1f}, Hartree-Fock {E_hf[0] - E_hf[6]:.1f}, measured 2.9 kcal/mol")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(twists, E_eht - E_eht.min(), "o-", color=TEAL, label="extended Hückel")
ax.plot(twists, E_hf - E_hf.min(), "s-", color=ORANGE, label="Hartree-Fock")
ax.axhline(2.9, color="k", ls="--", lw=1, label="measured barrier")
ax.set_xticks([0, 60, 120], ["0° eclipsed", "60° staggered", "120° eclipsed"])
ax.set_ylabel("energy (kcal/mol)")
ax.legend(frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The staggered form is lower**, by 2.4 kcal/mol, close to the measured 2.9. A theory with no electron repulsion in it finds the barrier.
- **Where it comes from**: filled C-H bond orbitals on the two ends overlap most when the hydrogens face each other. Two filled orbitals that overlap give a bonding and an antibonding pair, both full, and the antibonding one rises more than the bonding one falls: the $(\alpha \pm \beta)/(1 \pm S)$ of [Lecture 7.3](../ch07/03-chemical-bond.md).
- Hartree-Fock, with every electron and the repulsion between them, gives a curve of the same shape.

## Experiment 3: why water is bent

A.D. Walsh's idea (1953): plot every orbital energy against the bond angle. The shape of a molecule then follows from which orbitals are filled.

```{code-cell} python
def water(angle, r=0.958):
    """Water with H-O-H angle in degrees, in the xz plane."""
    half = np.deg2rad(angle) / 2
    return [("O", (0, 0, 0)), ("H", (r * np.sin(half), 0, r * np.cos(half))), ("H", (-r * np.sin(half), 0, r * np.cos(half)))]

angles = np.arange(90, 181, 5)
levels = np.array([eht(water(a))[0][:4] for a in angles])     # the four filled orbitals at each angle
E_water = 2 * levels.sum(axis=1)

print(f"lowest total energy at {angles[np.argmin(E_water)]} degrees (measured 104.5)")
print(f"with only the two lowest orbitals filled, the minimum is at {angles[np.argmin(levels[:, :2].sum(axis=1))]} degrees")
```

```{code-cell} python
:tags: [hide-input]

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.3))
for k, name, color in ((1, "1b$_2$", PURPLE), (2, "3a$_1$", TEAL), (3, "1b$_1$", ORANGE)):
    ax.plot(angles, levels[:, k], color=color, lw=2)
    ax.text(93, levels[0, k] + 0.1, name, color=color, va="bottom")
ax.set_ylim(-18.5, -14.2)
ax.set_xlim(90, 180)
ax.set_xticks([90, 120, 150, 180])
ax.set_xlabel("H-O-H angle (degrees)")
ax.set_ylabel("orbital energy (eV)")
ax2.plot(angles, E_water - E_water.min(), color="k", lw=2)
ax2.set_xticks([90, 120, 150, 180])
ax2.set_xlabel("H-O-H angle (degrees)")
ax2.set_ylabel("total energy (eV)")
for a in (ax, ax2):
    a.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Three orbitals move, one does not.** $1b_1$ is the oxygen $2p$ orbital standing out of the plane of the molecule: it overlaps with no hydrogen at any angle. ($2a_1$, mostly oxygen $2s$, lies below the frame at $-33$ eV and hardly moves.)
- **$1b_2$ wants a straight molecule**: it is the $2p$ orbital along the H-H direction, which overlaps the hydrogens best at 180°.
- **$3a_1$ wants a bent one**: in the straight molecule it is a pure $2p$ orbital with no overlap at all. Bending lets it bond to the hydrogens.
- **Count the electrons.** With four valence electrons (BeH$_2$) only $2a_1$ and $1b_2$ are filled and the molecule is straight. With eight (H$_2$O), $3a_1$ is filled too and the molecule bends.
- The method gets the **answer** right and the **number** wrong: 140° instead of 104.5°, with almost no energy between 140° and 180°. The reason comes below.

## Experiment 4: the $\pi$ bond, found and broken

Nothing in the three rules mentions $\sigma$ or $\pi$. Twist one CH$_2$ group of ethylene and watch the two orbitals nearest the gap:

```{code-cell} python
def ethylene(twist):
    """Ethylene with one CH2 group turned by `twist` degrees about the C=C bond."""
    r_cc, r_ch, tilt = 1.339, 1.087, np.deg2rad(121.3)
    atoms = [("C", (0, 0, -r_cc / 2)), ("C", (0, 0, r_cc / 2))]
    a = np.deg2rad(twist)
    for side in (+1, -1):
        atoms.append(("H", (side * r_ch * np.sin(tilt), 0, -r_cc / 2 + r_ch * np.cos(tilt))))
        atoms.append(("H", (side * r_ch * np.sin(tilt) * np.cos(a), side * r_ch * np.sin(tilt) * np.sin(a), r_cc / 2 - r_ch * np.cos(tilt))))
    return atoms

turn = np.arange(0, 91, 10)
results = [eht(ethylene(t)) for t in turn]
homo_lumo = np.array([E[5:7] for E, *_ in results])           # 12 valence electrons: orbital 5 is the highest filled
E_twist = np.array([E_total for *_, E_total, _ in results])

print("twist (degrees)   highest filled   lowest empty   total energy (eV)")
for t, (homo, lumo), e in zip(turn[::3], homo_lumo[::3], E_twist[::3]):
    print(f"{t:8d} {homo:20.2f} {lumo:14.2f} {e - E_twist[0]:14.2f}")
```

- **Flat ethylene**: the highest filled orbital is $\pi$, the two $2p$ orbitals side by side and in phase, and the lowest empty one is $\pi^*$. The pair is not symmetric about $-11.4$ eV, the energy of a carbon $2p$ orbital: with overlap in the equation, $\pi^*$ rises more than $\pi$ falls.
- **At 90°** the two $2p$ orbitals are perpendicular, their overlap is zero, and both orbitals return to the same energy. The $\pi$ bond is gone.
- **The cost**: 3.7 eV, 85 kcal/mol. The measured barrier to rotation about a C=C bond is about 65 kcal/mol. This is why *cis* and *trans* isomers can be kept in separate bottles.

Benzene has 30 valence electrons in 30 basis functions. Its $\pi$ orbitals are the ones built from $2p_z$ functions only:

```{code-cell} python
ring = []
for k in range(6):
    a = np.pi * k / 3
    ring += [("C", (1.397 * np.cos(a), 1.397 * np.sin(a), 0)), ("H", (2.481 * np.cos(a), 2.481 * np.sin(a), 0))]

E, C, E_total, benzene = eht(ring)
pz = [i for i, label in enumerate(benzene.ao_labels()) if "pz" in label]
pi = [i for i in range(len(E)) if np.isclose((C[pz, i]**2).sum(), (C[:, i]**2).sum())]

for i in pi:
    print(f"orbital {i:2d}   {E[i]:7.2f} eV   {'filled' if i < 15 else 'empty'}")
```

- **Hückel's pattern 1, 2, 2, 1** comes out of a calculation that was never told about rings or $\pi$ electrons.
- **Not Hückel's spacing**: $\alpha + 2\beta$, $\alpha + \beta$, $\alpha - \beta$, $\alpha - 2\beta$ would be evenly placed about $\alpha$. With overlap, the empty orbitals are pushed up further than the filled ones are pulled down.
- The lowest $\pi$ orbital lies below several $\sigma$ orbitals. Only the highest filled pair and the lowest empty pair, the ones that decide the chemistry, are $\pi$ orbitals with nothing in between.

One of the highest filled pair, in three dimensions. Drag to turn it; teal is positive, orange negative:

```{code-cell} python
from pyscf.tools import cubegen
import py3Dmol

def show_orbital(mol, coefficients, isovalue=0.03):
    """A surface of constant |orbital|, drawn around the molecule."""
    file = os.path.join(tempfile.gettempdir(), "orbital.cube")
    cubegen.orbital(mol, file, coefficients, nx=36, ny=36, nz=36)     # the orbital on a 36 x 36 x 36 grid
    cube = open(file).read()
    view = py3Dmol.view(width=460, height=360)
    view.addVolumetricData(cube, "cube", {"isoval": isovalue, "color": TEAL, "opacity": 0.85})
    view.addVolumetricData(cube, "cube", {"isoval": -isovalue, "color": ORANGE, "opacity": 0.85})
    view.addModel(mol.tostring(format="xyz"), "xyz")
    view.setStyle({"stick": {}})
    view.zoomTo()
    return view

show_orbital(benzene, C[:, pi[1]]).show()
```

## Where it fails

Pull two hydrogen atoms together:

```{code-cell} python
for R in (0.2, 0.4, 0.74, 1.0, 1.5, 2.5):
    print(f"R = {R:4.2f} angstrom   total energy {eht([('H', (0, 0, 0)), ('H', (0, 0, R))])[2]:7.2f} eV")
```

- **The energy keeps falling** as the atoms merge. There is no bond length: the molecule collapses.
- **What is missing**: the repulsion between the two nuclei, and between the two electrons. The total energy is only a sum of orbital energies.
- **What survives**: comparisons at fixed bond lengths, where the missing terms nearly cancel. Angles of rotation, the order and shape of orbitals, which geometry of two is lower. The bond angle of water is a borderline case, and the method gets it only roughly.

| | Hückel (Lecture 7.4) | extended Hückel | Hartree-Fock (Lecture 7.2) |
|---|---|---|---|
| electrons | $\pi$ only | all valence | all |
| diagonal of $\mathbf{H}$ | $\alpha$ | minus an ionization energy | computed |
| off-diagonal | $\beta$ for neighbors | from the overlap | computed |
| overlap $\mathbf{S}$ | the unit matrix | computed from the geometry | computed |
| electron repulsion | none | none | the average field |
| solved | once | once | until self-consistent |
| good for | $\pi$ levels of flat molecules | orbital shapes, angles, barriers to rotation | energies, bond lengths, spectra |

Its most famous use came two years later: following the orbitals of a molecule through a reaction. See [The Woodward-Hoffmann Rules](20-demo-woodward-hoffmann.md).

## Your turn

1. **The constant $K$.** Hoffmann chose $K = 1.75$. Recompute the barrier of ethane with `K=1.5` and `K=2.0` (`eht(ethane(0), K=1.5)`). How strongly does the answer depend on the choice? What would $K = 1$ mean for $H_{ij}$?
2. **Carbon dioxide.** Write `co2(angle)` on the model of `water` (C-O bond 1.16 Å, carbon in the middle) and find the angle of lowest energy. CO$_2$ has 16 valence electrons. Straight or bent?
3. **Ammonia.** Build ammonia with the nitrogen at height $h$ above the plane of the hydrogens (the function `nh3` of [Spectra from First Principles](14-demo-spectra.md) shows the geometry; N-H bond 1.012 Å) and plot the total energy for $h$ from 0 to 0.6 Å. Does extended Hückel find the pyramid? Compare with the double well computed in that lab.
4. **Hückel's $\beta$ from benzene.** From the two filled $\pi$ levels of benzene, $\alpha + 2\beta$ and $\alpha + \beta$, extract $\alpha$ and $\beta$. Then predict the two empty levels with Hückel's formulas and compare with the table above. Which way is the error, and why?
5. **Against Hartree-Fock.** Run `scf.RHF(gto.M(atom=methane, basis="6-31g*", verbose=0)).run()` and print the energies of the filled valence orbitals in eV (`mo_energy * 27.2114`; skip the first, the carbon $1s$). Which method is closer to the two measured bands of methane?
