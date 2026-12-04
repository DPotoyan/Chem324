---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Molecular Playground

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-molecular-playground.ipynb)


```{code-cell} python
import os, tempfile, contextlib
import numpy as np
import matplotlib.pyplot as plt
import py3Dmol
from rdkit import Chem
from rdkit.Chem import AllChem
from pyscf import gto, scf
from pyscf.tools import cubegen
from pyscf.hessian import thermo
from pyscf.geomopt.geometric_solver import optimize

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
A0 = 0.529177                                     # one bohr in angstrom
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
```

:::{note} **What this lab does**

- Type a molecule as one line of text. The notebook builds it, solves it by Hartree-Fock ([Lecture 7.2](../ch07/02-hartree-fock.md)) with [PySCF](https://pyscf.org/), and shows what the calculation knows about it. The worked example is acetone; every cell runs unchanged for any small organic molecule.
- **Experiment 1**: from a line of text to a structure in three dimensions.
- **Experiment 2**: the ladder of orbital energies.
- **Experiment 3**: the orbitals themselves, to turn with the mouse.
- **Experiment 4**: where the charge sits, and what the molecule looks like to a neighbor.
- **Experiment 5**: the vibrations and the infrared spectrum.
- **Your turn**: six short tasks at the end, each a different molecule.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs PySCF, the structure builder [RDKit](https://www.rdkit.org/) and two helpers. [Atoms with Hartree-Fock](11-demo-hartree-fock.md) introduces the three choices behind every calculation: the atoms, the basis and the method.

## Choose a molecule

The molecule is written in **SMILES**, the line notation that chemical databases use [@weininger1988]:

- **Atoms are their symbols, and hydrogens are left out.** `C` is methane, `O` is water, `CCO` is ethanol.
- **Bonds**: single bonds are not written, `=` is a double bond and `#` a triple bond. `C=O` is formaldehyde, `C#N` is hydrogen cyanide.
- **Branches go in parentheses.** `CC(=O)C` is acetone: a carbon, a second carbon that carries a doubly bonded oxygen, a third carbon.
- **Rings**: two atoms with the same digit are bonded, and lowercase letters are the atoms of an aromatic ring. `c1ccccc1` is benzene.
- **Charges go in square brackets**: `[NH4+]`, `CC(=O)[O-]`.

| molecule | SMILES | molecule | SMILES |
|---|---|---|---|
| water | `O` | ethylene | `C=C` |
| methanol | `CO` | butadiene | `C=CC=C` |
| ethanol | `CCO` | acetylene | `C#C` |
| dimethyl ether | `COC` | acetonitrile | `CC#N` |
| formaldehyde | `C=O` | methylamine | `CN` |
| acetone | `CC(=O)C` | benzene | `c1ccccc1` |
| acetic acid | `CC(=O)O` | pyridine | `c1ccncc1` |
| formamide | `NC=O` | furan | `c1ccoc1` |
| glycine | `NCC(=O)O` | phenol | `Oc1ccccc1` |

```{code-cell} python
SMILES = "CC(=O)C"        # acetone. Put your own molecule here, then run every cell below again.
BASIS = "6-31g*"          # the basis for the energy, the orbitals and the charges
SMALL = "3-21g"           # a smaller basis for the two slow steps: relaxing the structure, and the vibrations
```

- **How large?** Acetone takes about 20 seconds from top to bottom, benzene and pyridine up to a minute. The cost grows steeply with the number of basis functions ([Lecture 7.2](../ch07/02-hartree-fock.md), Problem 7), so stay below about a dozen atoms other than hydrogen, or follow task 6.
- **What kind?** Molecules with all electrons paired, made of H, C, N, O and F. That covers most of organic chemistry.

## Experiment 1: from a line of text to a structure

A SMILES string says which atoms are bonded. It does not say where they are. Two steps turn it into a structure:

1. **A first guess from a force field.** RDKit knows typical bond lengths and angles and treats the molecule as balls on springs (the springs of [Lecture 4.1](../ch04/01-molecular-degrees-of-freedom.md)). No electrons, no quantum mechanics, a few milliseconds.
2. **Relaxing it with quantum mechanics.** In the Born-Oppenheimer picture of [Lecture 7.3](../ch07/03-chemical-bond.md) the electronic energy $E(\vec{R}_1, \vec{R}_2, \ldots)$ is the potential energy of the nuclei, and the force on nucleus $A$ is minus its slope, $\vec{F}_A = -\partial E/\partial\vec{R}_A$. The program computes the forces, moves the atoms a little way along them, and repeats until the forces vanish. The structure it stops at is the bottom of a well: the **equilibrium structure**.

```{code-cell} python
def build(smiles, seed=7):
    """A first structure from a SMILES string: the symbols of the atoms and their positions (angstrom)."""
    rd = Chem.AddHs(Chem.MolFromSmiles(smiles))            # put back the hydrogens that SMILES leaves out
    AllChem.EmbedMolecule(rd, randomSeed=seed)             # rough positions in three dimensions
    AllChem.MMFFOptimizeMolecule(rd, maxIters=2000)        # balls and springs: the force field MMFF94
    xyz = rd.GetConformer().GetPositions()
    xyz = xyz - xyz.mean(axis=0)
    axes = np.linalg.svd(xyz)[2]                           # turn it: longest side along x, flattest along z
    axes[2] *= np.linalg.det(axes)                         # a rotation, never a mirror image
    return rd, [atom.GetSymbol() for atom in rd.GetAtoms()], xyz @ axes.T

def molecule(xyz, basis):
    """The molecule as PySCF wants it: atoms, positions (angstrom), basis, charge."""
    return gto.M(atom=list(zip(symbols, xyz)), basis=basis, charge=charge, verbose=0)

def relax(xyz, basis):
    """Move the atoms downhill on the Hartree-Fock energy until the forces vanish."""
    with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        relaxed = optimize(scf.RHF(molecule(xyz, basis)))  # the steps are taken by the library geomeTRIC
    return relaxed.atom_coords() * A0

rd, symbols, guess = build(SMILES)
charge = Chem.GetFormalCharge(rd)
xyz = relax(guess, SMALL)
```

```{code-cell} python
:tags: [hide-input]
def bonds():
    """Every bond as (i, j, name), with names such as C=O, C-H, and C~C for an aromatic bond."""
    marks = {1.0: "-", 1.5: "~", 2.0: "=", 3.0: "#"}
    out = []
    for bond in rd.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if symbols[i] == "H" or (symbols[j] != "H" and symbols[i] > symbols[j]):
            i, j = j, i
        out.append((i, j, symbols[i] + marks[bond.GetBondTypeAsDouble()] + symbols[j]))
    return out

def xyz_text(xyz, arrows=None):
    """The structure as text in the xyz format the viewer reads; `arrows` adds one displacement per atom."""
    rows = xyz if arrows is None else np.hstack([xyz, arrows])
    lines = [s + " " + " ".join(f"{v:.4f}" for v in row) for s, row in zip(symbols, rows)]
    return f"{len(symbols)}\n\n" + "\n".join(lines)

def stick_model(view, xyz, **where):
    view.addModel(xyz_text(xyz), "xyz", **where)
    view.setStyle({"stick": {"radius": 0.12}, "sphere": {"scale": 0.22}}, **where)

def spot(r):
    return {"x": float(r[0]), "y": float(r[1]), "z": float(r[2])}

lowered = scf.RHF(molecule(guess, SMALL)).run().e_tot - scf.RHF(molecule(xyz, SMALL)).run().e_tot
heavy = sum(s != "H" for s in symbols)
print(f"{SMILES}: {len(symbols)} atoms ({heavy} other than hydrogen), {molecule(xyz, SMALL).nelectron} electrons")
print(f"relaxing lowered the Hartree-Fock energy by {lowered * 2625.5:.1f} kJ/mol\n")
print("bond    how many   force field   Hartree-Fock   (angstrom)")
for name in dict.fromkeys(b[2] for b in bonds()):
    pairs = [(i, j) for i, j, n in bonds() if n == name]
    before = np.mean([np.linalg.norm(guess[i] - guess[j]) for i, j in pairs])
    after = np.mean([np.linalg.norm(xyz[i] - xyz[j]) for i, j in pairs])
    print(f"{name:6s} {len(pairs):6d} {before:14.3f} {after:14.3f}")

view = py3Dmol.view(width=460, height=330)
stick_model(view, xyz)
for k, (s, r) in enumerate(zip(symbols, xyz)):
    view.addLabel(f"{s}{k}", {"position": spot(r), "fontSize": 13, "fontColor": "black",
                              "backgroundColor": "white", "backgroundOpacity": 0.6, "inFront": True})
view.zoomTo()
view.show()
```

- **Drag to turn it, scroll to zoom.** Each atom carries its symbol and its number in the lists `symbols` and `xyz`. The numbers count from zero, as Python does, and later cells refer to them.
- **The force field was nearly right.** Its bond lengths are within 0.02 Å of the quantum ones, and relaxing lowered the energy by only 4 kJ/mol, about 1% of one bond energy. This is why the cheap guess comes first: the expensive method starts next to the answer.
- **Against experiment**: the relaxed C=O bond, 1.211 Å, and the C-C bonds, 1.515 Å, are close to the measured 1.21 Å and 1.52 Å. Part of that is luck. A small basis makes bonds too long, and Hartree-Fock makes them too short, because one determinant leaves out the correlation that keeps electrons apart in a bond ([Lecture 7.2](../ch07/02-hartree-fock.md)). Here the two errors cancel. With `SMALL = "6-31g*"` the C=O bond comes out at 1.19 Å.
- **One structure, not all of them.** A flexible molecule has several wells (rotations about single bonds), and the downhill walk finds only the one nearest its start. Change `seed` in `build` to start somewhere else.

## Experiment 2: the ladder of orbital energies

One Hartree-Fock calculation at the relaxed structure, in the larger basis. With $N$ electrons, all paired, the $N/2$ orbitals of lowest energy are filled.

```{code-cell} python
mol = molecule(xyz, BASIS)
mf = scf.RHF(mol).run()
n_occ = mol.nelectron // 2                        # filled orbitals, two electrons in each
levels = mf.mo_energy * EV                        # orbital energies in eV, lowest first
homo, lumo = levels[n_occ - 1], levels[n_occ]

print(f"{mol.nao} basis functions, so {mol.nao} orbitals; {n_occ} of them are filled")
print(f"energy of the molecule            {mf.e_tot:12.5f} hartree")
print(f"highest filled orbital (HOMO)     {homo:8.2f} eV")
print(f"lowest empty orbital (LUMO)       {lumo:8.2f} eV")
print(f"deepest orbitals (eV): " + " ".join(f"{e:.0f}" for e in levels[levels < -100]))
```

```{code-cell} python
:tags: [hide-input]
fig, ax = plt.subplots(figsize=(4.4, 4.6))
shown = [(k, e) for k, e in enumerate(levels) if -45 < e < lumo + 7]
rows = []                                         # levels closer than 0.08 eV are drawn side by side
for k, e in shown:
    if rows and abs(e - rows[-1][-1][1]) < 0.08:
        rows[-1].append((k, e))
    else:
        rows.append([(k, e)])
for row in rows:
    for m, (k, e) in enumerate(row):
        x0 = (m - len(row) / 2) * 0.5
        ax.plot([x0 + 0.04, x0 + 0.46], [e, e], color=TEAL if k < n_occ else ORANGE, lw=2.2)
ax.annotate("", xy=(1.05, lumo), xytext=(1.05, homo), arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.2))
ax.text(1.15, (homo + lumo) / 2, f"{lumo - homo:.1f} eV", va="center", color=GRAY, fontsize=10)
ax.text(-1.15, homo, "HOMO", va="center", ha="right", color=TEAL, fontsize=10)
ax.text(-1.15, lumo, "LUMO", va="center", ha="right", color=ORANGE, fontsize=10)
ax.set_xlim(-2.6, 2.6); ax.set_xticks([])
ax.set_ylabel("orbital energy (eV)")
for side in ("top", "right", "bottom"):
    ax.spines[side].set_visible(False)
plt.tight_layout(); plt.show()
```

- **Filled levels are teal, empty ones orange.** The four deepest orbitals, far below the frame, are the 1s shells of oxygen and the three carbons, almost unchanged from the atoms ([Lecture 7.2](../ch07/02-hartree-fock.md): the chemical shift is the small change).
- **Ionization energy.** By Koopmans' theorem, removing an electron from the HOMO costs about $-\varepsilon_\text{HOMO}$ = 11.1 eV. The measured ionization energy of acetone is 9.70 eV. The estimate is too high because the other electrons are not allowed to relax around the hole.
- **The gap is not a colour.** The 15.5 eV between HOMO and LUMO is far more than the 4.5 eV of acetone's first absorption band. An empty Hartree-Fock orbital is computed for an extra electron that feels all $N$ others, so it lies too high. [From a Bond to a Molecule](13-demo-bonds-and-molecules.md) computes absorption energies properly.

## Experiment 3: the orbitals in three dimensions

An orbital is a sum of basis functions, $\varphi_i(\vec{r}) = \sum_\mu c_{\mu i}\, f_\mu(\vec{r})$, and the calculation returned the coefficients $c_{\mu i}$ (the columns of `mf.mo_coeff`). To draw an orbital, evaluate it on a box of points around the molecule and ask for the surface on which it has one chosen value.

```{code-cell} python
grid = cubegen.Cube(mol, 32, 32, 32, margin=5.0)  # a box of 32 x 32 x 32 points around the molecule
points = grid.get_coords()                        # their positions (bohr)
f_at_points = mol.eval_gto("GTOval", points)      # every basis function at every point

def orbital_number(name):
    """'HOMO', 'HOMO-1', 'LUMO', 'LUMO+2', ... -> the position of that orbital in the list."""
    shift = int(name[4:] or 0)
    return n_occ - 1 + shift if name.startswith("HOMO") else n_occ + shift

def orbital(name):
    """The orbital at every point of the box."""
    return f_at_points @ mf.mo_coeff[:, orbital_number(name)]
```

```{code-cell} python
:tags: [hide-input]
def cube(values):
    """Values on the box as text in the cube format the viewer reads."""
    with tempfile.TemporaryDirectory() as folder:
        file = os.path.join(folder, "box.cube")
        grid.write(values.reshape(grid.nx, grid.ny, grid.nz), file)
        return open(file).read()

def show_orbitals(names, isovalue=0.05):
    """The surfaces orbital = +isovalue (teal) and -isovalue (orange), one panel per orbital."""
    view = py3Dmol.view(viewergrid=(1, len(names)), width=330 * len(names), height=330, linked=True)
    for column, name in enumerate(names):
        text = cube(orbital(name))
        for sign, colour in ((+1, TEAL), (-1, ORANGE)):
            view.addVolumetricData(text, "cube", {"isoval": sign * isovalue, "color": colour, "opacity": 0.85},
                                   viewer=(0, column))
        stick_model(view, xyz, viewer=(0, column))
        view.addLabel(f"{name}, {levels[orbital_number(name)]:.1f} eV",
                      {"position": spot([0, xyz[:, 1].min() - 2.2, 0]), "fontColor": "black", "backgroundOpacity": 0},
                      viewer=(0, column))
    view.zoomTo()
    view.rotate(-35, "x")                         # tip the flat side of the molecule away a little
    view.show()

show_orbitals(["HOMO", "LUMO"])
```

- **Teal is positive, orange negative**, as in [Lecture 7.4](../ch07/04-molecular-orbitals.md). Where the colour changes the orbital passes through zero: a node. The two panels turn together.
- **The HOMO of acetone is a lone pair on the oxygen.** It is a p orbital of the oxygen lying in the plane of the heavy atoms, across the C=O bond, with some of the neighboring C-C bonds mixed in. Chemists call it $n$, for nonbonding.
- **The LUMO is the antibonding $\pi^*$ orbital of C=O.** It has a lobe above and below the plane on each atom and a node between carbon and oxygen. It is larger on the carbon: the two-level problem with unequal levels of [Lecture 7.3](../ch07/03-chemical-bond.md) puts the bonding combination mostly on the electronegative atom and the antibonding one mostly on the other. An electron pair arriving from another molecule goes into this orbital, which is why nucleophiles attack the carbon of a carbonyl group.
- **Any orbital**: `show_orbitals(["HOMO-1", "HOMO", "LUMO", "LUMO+1"])`. Just below the HOMO is the $\pi$ bond of C=O, and below that the $\sigma$ bonds.

## Experiment 4: where the charge sits

Three ways to ask the same question, from the roughest to the most useful.

- **The dipole moment**: one vector for the whole molecule. It is an observable, measured from the microwave spectrum in an electric field.
- **Atomic charges**: one number per atom. They need a rule for dividing the cloud among the atoms, and no rule is forced on us. The rule used here is Mulliken's: the electrons in the overlap of two basis functions are split evenly between their atoms.
- **The electrostatic potential** $\Phi(\vec{r})$: what a neighbor feels. A small charge $q$ placed at $\vec{r}$ has the energy $q\,\Phi(\vec{r})$. The nuclei, with charges $Z_A$ at $\vec{R}_A$, raise the potential and the electron cloud of density $\rho$ lowers it (atomic units):

$$
\Phi(\vec{r}) = \sum_A \frac{Z_A}{|\vec{r} - \vec{R}_A|} - \int \frac{\rho(\vec{r}')}{|\vec{r} - \vec{r}'|}\, d\tau'
$$

```{code-cell} python
dm = mf.make_rdm1()                               # the density matrix: the cloud of all the electrons
dipole = mf.dip_moment(verbose=0)                 # a vector, in debye
charges = mf.mulliken_pop(verbose=0)[1]           # Mulliken's charge of each atom

def potential(mol, dm, points, block=300):
    """The electrostatic potential (hartree per unit charge) at each point (bohr): nuclei minus cloud."""
    phi = np.zeros(len(points))
    for start in range(0, len(points), block):
        # the integrals <f_mu| 1/|r - point| |f_nu>, one matrix for every point
        one_over_distance = mol.intor("int1e_grids", grids=points[start:start + block])
        phi[start:start + block] = -np.einsum("pmn,mn->p", one_over_distance, dm)
    for Z, R in zip(mol.atom_charges(), mol.atom_coords()):
        phi += Z / np.linalg.norm(points - R, axis=1)
    return phi

density = ((f_at_points @ dm) * f_at_points).sum(axis=1)       # electrons per cubic bohr, at every point
phi = potential(mol, dm, points)
```

```{code-cell} python
:tags: [hide-input]
EDGE = 0.002                                      # the density (electrons per cubic bohr) that marks the edge
near_edge = np.abs(np.log(density / EDGE)) < 0.25
nearest = lambda p: np.argmin(np.linalg.norm(mol.atom_coords() - p, axis=1))
low = points[near_edge][np.argmin(phi[near_edge])]
high = points[near_edge][np.argmax(phi[near_edge])]
print(f"dipole moment {np.linalg.norm(dipole):.2f} D")
print(f"lowest potential on the edge  {phi[near_edge].min() * EV:+.2f} V, next to {symbols[nearest(low)]}{nearest(low)}")
print(f"highest potential on the edge {phi[near_edge].max() * EV:+.2f} V, next to {symbols[nearest(high)]}{nearest(high)}")

view = py3Dmol.view(viewergrid=(1, 2), width=680, height=340, linked=True)
view.addVolumetricData(cube(density), "cube",
                       {"isoval": EDGE, "opacity": 0.92, "voldata": cube(phi), "volformat": "cube",
                        "volscheme": {"gradient": "rwb", "min": -0.06, "max": 0.06}}, viewer=(0, 0))
view.addModel(xyz_text(xyz), "xyz", viewer=(0, 0))
view.setStyle({"stick": {"radius": 0.12}}, viewer=(0, 0))
stick_model(view, xyz, viewer=(0, 1))
for q, r in zip(charges, xyz):
    view.addLabel(f"{q:+.2f}", {"position": spot(r), "fontSize": 13, "fontColor": "black",
                                "backgroundColor": "white", "backgroundOpacity": 0.6, "inFront": True}, viewer=(0, 1))
view.zoomTo()
view.show()
```

- **Left: the edge of the molecule, painted with the potential.** The surface is where the electron density has fallen to 0.002 electrons per cubic bohr, roughly where a neighboring molecule stops. Red is negative potential (a positive charge is attracted), blue positive, white near zero; the colour scale runs from $-1.6$ V to $+1.6$ V.
- **Acetone's oxygen is the red end**, with the lowest potential right where the lone pair of Experiment 3 points. A hydrogen bond from water goes there. The blue patches lie over the methyl hydrogens and over the carbon of the C=O group, the atom on which the LUMO of Experiment 3 is largest. [QM/MM, a Molecule in Water](22-demo-qmmm.md) puts water molecules at exactly that spot.
- **Right: Mulliken's charges.** They tell the same story in numbers: $-0.54$ on the oxygen, $+0.54$ on the carbon it is bonded to. Each methyl carbon carries $-0.59$, offset by its three hydrogens, so a methyl group as a whole is nearly neutral. Treat these numbers as a sketch. Another basis gives other numbers (task 4), while the dipole moment and the potential settle down.
- **The dipole moment**, 3.2 D, points along the C=O bond. The measured value is 2.88 D. Hartree-Fock makes polar bonds too polar, typically by 10%.

## Experiment 5: the vibrations and the infrared spectrum

At the bottom of the well the energy is a parabola in every direction. [Lecture 4.3](../ch04/03-molecular-vibrations.md) turned that statement into a recipe:

1. **The force-constant matrix** $K$: the second derivatives of the energy with respect to the positions of the atoms. PySCF computes it from the wavefunction (`Hessian`).
2. **The normal modes**: divide by the masses and diagonalize. Each eigenvector is the shape of one vibration and each eigenvalue gives its frequency. [Spectra from First Principles](14-demo-spectra.md) does this step by hand; here one function call does it.
3. **The intensities**: light is absorbed in proportion to the square of the change of the dipole moment along the mode. Push the atoms a little way along each mode and compute the dipole again.

```{code-cell} python
small = molecule(xyz, SMALL)
mf_small = scf.RHF(small).run()
K = mf_small.Hessian().kernel()                   # the second derivatives of the energy
modes = thermo.harmonic_analysis(small, K, imaginary_freq=False)
wavenumbers, shapes = modes["freq_wavenumber"], modes["norm_mode"]

def intensities(step=0.01):
    """Relative infrared intensity of every mode: the squared change of the dipole along it."""
    mu0 = mf_small.dip_moment(verbose=0)
    out = []
    for shape in shapes:
        moved = small.set_geom_(small.atom_coords() + step * shape, unit="Bohr", inplace=False)
        mu = scf.RHF(moved).run(dm0=mf_small.make_rdm1()).dip_moment(verbose=0)
        out.append(np.sum((mu - mu0) ** 2))
    out = np.array(out)
    return out / out.max() if out.max() > 1e-10 else 0 * out   # all zero: no mode changes the dipole

SCALE = 0.9                                       # Hartree-Fock wavenumbers come out about 10% too high
strength = intensities()
```

```{code-cell} python
:tags: [hide-input]
def describe(shape):
    """Name the bond that stretches most in a mode, or call the mode a bend."""
    best, name = 0, ""
    for i, j, label in bonds():
        along = (xyz[i] - xyz[j]) / np.linalg.norm(xyz[i] - xyz[j])
        stretch = abs((shape[i] - shape[j]) @ along)
        if stretch > best:
            best, name = stretch, label
    return name + " stretch" if best > 0.5 * np.linalg.norm(shape, axis=1).max() else "bend or twist"

scaled = SCALE * wavenumbers
window = (scaled > 400) & (scaled < 4000)         # the range of an ordinary infrared instrument
strength = strength / max(strength[window].max(initial=0), 1e-12)
strongest = [k for k in np.argsort(-strength) if window[k]][:5] or [int(np.argmax(wavenumbers))]
print(f"{len(wavenumbers)} vibrations, from {wavenumbers.min():.0f} to {wavenumbers.max():.0f} cm^-1")
if wavenumbers.min() < 0:
    print("a negative wavenumber: this structure is a saddle, not a well (see the bullets)")
print("\nthe five strongest bands between 400 and 4000 cm^-1")
print("mode   computed   x 0.9   strength   motion")
for k in sorted(strongest, key=lambda k: -scaled[k]):
    print(f"{k:4d} {wavenumbers[k]:9.0f} {scaled[k]:8.0f} {strength[k]:9.2f}    {describe(shapes[k])}")

axis = np.linspace(400, 4000, 3600)
width = 12.0                                      # half width of each band (cm^-1)
curve = 0 * axis + sum(s * width**2 / ((axis - w)**2 + width**2) for w, s in zip(scaled[window], strength[window]))
fig, ax = plt.subplots(figsize=(7.4, 3.3))
ax.fill_between(axis, curve, color=TEAL, alpha=0.25)
ax.plot(axis, curve, color=TEAL, lw=1.4)
for k in strongest[:3]:
    ax.text(scaled[k], curve[np.argmin(abs(axis - scaled[k]))] + 0.04, f"{scaled[k]:.0f}", ha="center", fontsize=9)
ax.set_xlim(4000, 400); ax.set_ylim(0, 1.25 * max(curve.max(), 1e-9))
ax.set_xlabel(r"wavenumber (cm$^{-1}$), computed $\times$ 0.9"); ax.set_ylabel("absorption")
ax.set_yticks([])
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
plt.tight_layout(); plt.show()
```

- **Read it like a measured spectrum.** The axis runs from high wavenumber to low, as infrared spectra are drawn. Compare with the group frequencies of [Lecture 4.3](../ch04/03-molecular-vibrations.md).
- **The tallest band is the C=O stretch**, at 1745 cm$^{-1}$ after scaling. The measured band of acetone vapor is at 1731 cm$^{-1}$. It is strong for the reason given in Lecture 4.3: stretching a very polar bond changes the dipole moment a great deal.
- **The C-H stretches near 2900 cm$^{-1}$ are weak**, although there are six of them: a C-H bond is hardly polar.
- **Why multiply by 0.9?** Hartree-Fock makes bonds too stiff, and the calculation is harmonic while real bonds are not (Lecture 4.3). Both errors raise the wavenumber, by about the same fraction for every bond, so one factor repairs most of it.
- **A warning about the small basis**: O-H stretches come out about 5% too low after scaling in `3-21g`. Task 2 repairs that with the larger basis.
- **A negative wavenumber** in the list means the energy goes down along that mode: the walk of Experiment 1 stopped on a saddle, usually a methyl group caught halfway through a rotation. Start from another `seed`.

Pick a mode and watch it move:

```{code-cell} python
MODE = strongest[0]       # the strongest band. Put the number of any mode here (the first column of the table).

swing = 0.35 * shapes[MODE] / np.abs(shapes[MODE]).max()       # the largest displacement drawn is 0.35 angstrom
view = py3Dmol.view(width=440, height=320)
view.addModel(xyz_text(xyz, swing), "xyz", {"vibrate": {"frames": 12, "amplitude": 1.0}})
view.setStyle({"stick": {"radius": 0.12}, "sphere": {"scale": 0.22}})
view.zoomTo()
view.animate({"loop": "backAndForth", "interval": 50})
view.show()
```

- **In the C=O stretch the carbon moves more than the oxygen**: the two move against each other with the center of mass at rest, so the lighter atom takes the larger step. The amplitudes are exaggerated; the real zero-point swing is a few picometers ([Lecture 4.2](../ch04/02-quantum-harmonic-oscillator.md)).
- **Low modes are floppy motions of the whole molecule.** Try `MODE = 0`: the methyl groups turning.

## Your turn

1. **Two isomers.** Run the notebook for ethanol, `CCO`, and for dimethyl ether, `COC`: same atoms, different bonds. Which has the lower energy, and by how many kJ/mol (1 hartree = 2625.5 kJ/mol)? Which has the larger dipole moment? One isomer has a small band near 3500 cm$^{-1}$ that the other lacks: which bond is it? (In liquid ethanol hydrogen bonds make this band broad and strong.)
2. **A better basis for the vibrations.** For ethanol set `SMALL = "6-31g*"` and rerun. Print `SCALE * wavenumbers[-1]`: where is the O-H stretch now? A free O-H stretch is measured between 3650 and 3700 cm$^{-1}$. What did the better basis cost in time?
3. **Acid strength on a surface.** Compare the highest potential on the edge of ethanol and of acetic acid (`CC(=O)O`). Which hydrogen is it next to in each? Their p$K_a$ values are 16 and 4.8: does the more acidic hydrogen sit at the higher potential? Phenol (`Oc1ccccc1`, p$K_a$ 10) takes about a minute.
4. **Charges are a choice.** For water (`O`) note the Mulliken charge of the oxygen and the dipole moment with `BASIS` set to `"sto-3g"`, `"6-31g*"` and `"cc-pvtz"`. Which of the two quantities settles down? The measured dipole moment is 1.85 D.
5. **Aromatic rings.** Run benzene, then pyridine (`c1ccncc1`). Benzene's ladder has pairs of levels side by side: which orbitals of [Lecture 7.4](../ch07/04-molecular-orbitals.md) are they? Show `["HOMO-1", "HOMO", "LUMO", "LUMO+1"]` for benzene and `["HOMO-2", "HOMO-1", "HOMO", "LUMO"]` for pyridine. Which orbital of pyridine lies in the plane of the ring and has no partner among benzene's $\pi$ orbitals? Where does the potential map say an acid will attach?
6. **Something bigger.** Caffeine is `Cn1cnc2c1c(=O)n(C)c(=O)n2C`, aspirin `CC(=O)Oc1ccccc1C(=O)O`. Set `BASIS = "sto-3g"`, replace the line `xyz = relax(guess, SMALL)` by `xyz = guess`, and run Experiments 1 to 4 only. Where would a hydrogen-bond donor attach to caffeine?
