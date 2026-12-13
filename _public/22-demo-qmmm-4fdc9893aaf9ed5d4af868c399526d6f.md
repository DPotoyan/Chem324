---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: QM/MM, a Molecule in Water

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-qmmm.ipynb)

```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.interpolate import CubicSpline
import py3Dmol
from pyscf import gto, scf, qmmm, tdscf

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
KCAL = 627.51                                     # one hartree in kcal/mol
A0 = 0.529177                                     # one bohr in angstrom
DEBYE = 2.541746                                  # one atomic unit of dipole moment in debye
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
CHANGE = LinearSegmentedColormap.from_list("change", [CARDINAL, "white", TEAL])    # fewer electrons, same, more
```

:::{note} **What this lab does**

- Chemistry happens in surroundings: a solvent, a protein. A quantum calculation of everything is out of reach, since its cost grows steeply with the number of electrons ([Lecture 7.2](../ch07/02-hartree-fock.md)). Most of the surroundings, though, only push and pull on the part where bonds or electrons change.
- **QM/MM** treats that part with quantum mechanics (QM) and everything else as classical atoms carrying fixed charges, the "molecular mechanics" (MM) of force fields. The idea goes back to Warshel and Levitt's study of an enzyme [@warshel1976] and became a general tool with the work of Field, Bash and Karplus [@field1990]. Karplus, Levitt and Warshel shared the 2013 Nobel Prize in Chemistry for it.
- **Experiment 1**: a molecule seen from outside. Why a few point charges can stand in for a cloud of electrons.
- **Experiment 2**: one hydrogen bond, computed four ways.
- **Experiment 3**: the surroundings polarize the molecule.
- **Experiment 4**: a solvent changes the colour of a molecule.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. [A Molecular Playground](21-demo-molecular-playground.md) is the companion lab on single molecules, and its worked example, acetone, returns here in Experiment 4.

## The idea in one equation

Split the atoms into two groups.

- **The quantum part**: electrons at positions $\vec{r}_i$ and nuclei with charges $Z_A$ at $\vec{R}_A$, described by a wavefunction as in all of Chapter 7.
- **The classical part**: atoms $k$ at fixed positions $\vec{R}_k$, each a point charge $q_k$. They have no electrons of their own.

The electrons and nuclei of the quantum part feel the classical charges through Coulomb's law. In atomic units,

$$
\hat{H} = \hat{H}_\text{QM} \;-\; \sum_i \sum_k \frac{q_k}{|\vec{r}_i - \vec{R}_k|} \;+\; \sum_A \sum_k \frac{Z_A\, q_k}{|\vec{R}_A - \vec{R}_k|}
$$

- **The first sum is the new physics.** It is a one-electron operator, like the attraction to the nuclei, so it is simply added to the Hartree-Fock equations and costs almost nothing. The orbitals are then solved *in the field of the surroundings*: the cloud can shift in response.
- **What point charges cannot do** is keep molecules apart at short range (that is the Pauli principle, and they have no electrons) or attract by dispersion ([Lecture 6.2](../ch06/02-perturbation-theory.md), Problem 7). Force fields add both with one formula for each pair of atoms a distance $R$ apart, the **Lennard-Jones energy**

$$
E_\text{LJ}(R) = 4\epsilon\left[\left(\frac{\sigma}{R}\right)^{12} - \left(\frac{\sigma}{R}\right)^{6}\right]
$$

  with a size $\sigma$ and a depth $\epsilon$ for each kind of atom.

The classical water used here is **TIP3P** [@jorgensen1983], the water of many simulations of proteins: a rigid molecule with three point charges and a Lennard-Jones term on the oxygen only.

```{code-cell} python
# the classical water TIP3P: three point charges on a rigid frame
Q_O, Q_H = -0.834, +0.417                         # charges, in units of the proton charge
R_OH, HOH = 0.9572, np.radians(104.52)            # bond length (angstrom) and angle
SIGMA, EPSILON = 3.1506, 0.1521                   # Lennard-Jones size (angstrom) and depth (kcal/mol), on oxygen
CHARGES = np.array([Q_O, Q_H, Q_H])

def atoms_of(*waters):
    """Water molecules as quantum atoms, in the form PySCF reads."""
    return [(symbol, tuple(r)) for water in waters for symbol, r in zip("OHH", water)]

def point_charges(waters):
    """Water molecules as classical atoms: their positions (angstrom) and their charges."""
    return np.concatenate(waters), np.tile(CHARGES, len(waters))

def hartree_fock(atoms, positions=(), charges=(), basis="6-31g*"):
    """Hartree-Fock for the quantum atoms, in the field of classical point charges if there are any."""
    mf = scf.RHF(gto.M(atom=atoms, basis=basis, verbose=0))
    if len(charges):
        mf = qmmm.mm_charge(mf, np.array(positions), np.array(charges), unit="Angstrom")
    return mf.run()

def lennard_jones(R):
    """Lennard-Jones energy (kcal/mol) of two water oxygens a distance R (angstrom) apart."""
    return 4 * EPSILON * ((SIGMA / R)**12 - (SIGMA / R)**6)

def coulomb(water1, water2):
    """Coulomb energy (kcal/mol) between the point charges of two classical waters."""
    distance = np.linalg.norm(water1[:, None] - water2[None], axis=2) / A0
    return (np.outer(CHARGES, CHARGES) / distance).sum() * KCAL
```

- **`qmmm.mm_charge`** is the whole method: it adds the two sums of the equation above to a PySCF calculation.
- **The basis** is `6-31g*` throughout, the basis force fields were built around. Experiment 1 shows why.

```{code-cell} python
:tags: [hide-input]
def water(oxygen, axis, side):
    """Positions of O, H, H (angstrom). `axis` points from the oxygen to the midpoint of the two
    hydrogens; `side` picks the plane the hydrogens lie in."""
    axis = np.array(axis, float) / np.linalg.norm(axis)
    side = np.array(side, float) - np.dot(side, axis) * axis
    side /= np.linalg.norm(side)
    reach = R_OH * np.array([np.cos(HOH / 2), np.sin(HOH / 2)])
    oxygen = np.array(oxygen, float)
    return np.array([oxygen, oxygen + reach[0] * axis + reach[1] * side, oxygen + reach[0] * axis - reach[1] * side])

def dimer(R, tilt=57.0):
    """Two waters joined by one hydrogen bond. The donor's oxygen is at the origin with one O-H along x;
    the acceptor's oxygen is at (R, 0, 0), its axis tipped by `tilt` degrees from the O...O line."""
    donor = water([0, 0, 0], [np.cos(HOH / 2), np.sin(HOH / 2), 0], [1, 0, 0])
    t = np.radians(tilt)
    return donor, water([R, 0, 0], [np.cos(t), 0, np.sin(t)], [0, 1, 0])

def cage(R=2.8):
    """A water at the origin and four neighbors at O...O distance R, arranged as in ice: the central
    molecule gives two hydrogen bonds and takes two."""
    center = water([0, 0, 0], [0, 0, 1], [1, 0, 0])
    t = np.radians(54.75)                         # half the tetrahedral angle
    shell = []
    for hydrogen in center[1:]:                   # two neighbors take a hydrogen bond from the center
        out = hydrogen / np.linalg.norm(hydrogen)
        sign = np.sign(out[0])
        shell.append(water(R * out, np.cos(t) * out + np.sin(t) * sign * np.array([0, 1, 0]), np.cross(out, [0, 1, 0])))
    for sign in (+1, -1):                         # two neighbors give one to the lone pairs of the center
        out = np.array([0, sign * np.sin(t), -np.cos(t)])
        axis = -np.cos(HOH / 2) * out + np.sin(HOH / 2) * sign * np.array([1, 0, 0])
        shell.append(water(R * out, axis, -out))
    return center, shell

def potential(mol, dm, points, block=300):
    """The electrostatic potential (hartree per unit charge) at each point (bohr): nuclei minus cloud.
    The same function as in the lab A Molecular Playground."""
    phi = np.zeros(len(points))
    for start in range(0, len(points), block):
        one_over_distance = mol.intor("int1e_grids", grids=points[start:start + block])
        phi[start:start + block] = -np.einsum("pmn,mn->p", one_over_distance, dm)
    for Z, R in zip(mol.atom_charges(), mol.atom_coords()):
        phi += Z / np.linalg.norm(points - R, axis=1)
    return phi

def density_on(mf, points):
    """Electron density of a calculation at each point (bohr)."""
    f = mf.mol.eval_gto("GTOval", points)
    return ((f @ mf.make_rdm1()) * f).sum(axis=1)
```

## Experiment 1: a molecule seen from outside

Can three point charges stand in for the ten electrons and three nuclei of a water molecule? A neighbor feels the molecule only through its **electrostatic potential** $\Phi(\vec{r})$, the energy of a unit charge placed at $\vec{r}$ (defined in [A Molecular Playground](21-demo-molecular-playground.md), Experiment 4). So the test is this:

1. Compute $\Phi$ of a Hartree-Fock water molecule at a few thousand points in a shell around it, where a neighbor could be.
2. Put one charge on each nucleus and choose the three charges that reproduce those values best (least squares, with the total charge fixed at zero).

```{code-cell} python
RADIUS = {"H": 1.2, "C": 1.7, "N": 1.55, "O": 1.52}            # van der Waals radii (angstrom)

def fit_charges(mf, inner=1.4, outer=2.0):
    """One charge per nucleus, chosen to reproduce the potential of the molecule in a shell around it."""
    mol = mf.mol
    R = mol.atom_coords()
    radii = np.array([RADIUS[mol.atom_symbol(a)] for a in range(mol.natm)]) / A0
    box = np.random.default_rng(0).uniform(R.min(axis=0) - 8, R.max(axis=0) + 8, size=(40000, 3))
    reach = (np.linalg.norm(box[:, None] - R, axis=2) / radii).min(axis=1)
    points = box[(reach > inner) & (reach < outer)]            # between 1.4 and 2.0 radii from the nearest atom
    A = 1 / np.linalg.norm(points[:, None] - R, axis=2)        # the potential of a unit charge on each nucleus
    n = mol.natm                                               # least squares, with the total charge fixed
    M = np.ones((n + 1, n + 1)); M[:n, :n] = A.T @ A; M[n, n] = 0
    return np.linalg.solve(M, np.append(A.T @ potential(mol, mf.make_rdm1(), points), mol.charge))[:n]

one = water([0, 0, 0], [0, 0, 1], [1, 0, 0])                   # a water molecule in the xz plane
alone = hartree_fock(atoms_of(one))
fitted = fit_charges(alone)
dipole_of = lambda charges: np.linalg.norm(charges @ one) / A0 * DEBYE

print("                       charge on O   charge on H   dipole (D)")
print(f"fitted to Hartree-Fock {fitted[0]:10.3f} {fitted[1]:13.3f} {dipole_of(fitted):11.2f}")
print(f"TIP3P                  {Q_O:10.3f} {Q_H:13.3f} {dipole_of(CHARGES):11.2f}")
print(f"Hartree-Fock cloud itself {np.linalg.norm(alone.dip_moment(verbose=0)):32.2f}")
print(f"measured, one molecule in the gas {1.85:24.2f}")
```

```{code-cell} python
:tags: [hide-input]
span = np.linspace(-4.2, 4.2, 140)                 # an even number of points, so none lands on a nucleus
X, Z = np.meshgrid(span, span)
plane = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], axis=1) / A0
phi_qm = (potential(alone.mol, alone.make_rdm1(), plane) * EV).reshape(X.shape)
inside = density_on(alone, plane).reshape(X.shape)

cut = np.linspace(-4.5, 4.5, 180)                 # a line along the symmetry axis
line = np.stack([0 * cut, 0 * cut, cut], axis=1) / A0
phi_line = potential(alone.mol, alone.make_rdm1(), line) * EV
from_charges = lambda q: sum(qk / np.linalg.norm(line - rk / A0, axis=1) for qk, rk in zip(q, one)) * EV
rho_line = density_on(alone, line)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.5), gridspec_kw=dict(width_ratios=[1, 1.15]))
image = ax1.contourf(X, Z, np.clip(phi_qm, -2.2, 2.2), levels=np.linspace(-2.2, 2.2, 23), cmap="RdBu")
ax1.contour(X, Z, inside, levels=[0.002], colors="k", linewidths=0.9, linestyles="--")
for symbol, r in zip("OHH", one):
    ax1.text(r[0], r[2], symbol, ha="center", va="center", fontsize=10, fontweight="bold")
ax1.set_aspect("equal"); ax1.set_xlabel("x (Å)"); ax1.set_ylabel("z (Å)")
fig.colorbar(image, ax=ax1, ticks=[-2, -1, 0, 1, 2], shrink=0.85, label="potential (V)")

outside = rho_line < 0.002
ax2.axvspan(cut[~outside].min(), cut[~outside].max(), color=GRAY, alpha=0.15, lw=0)
ax2.plot(cut, phi_line, color="k", lw=2, label="Hartree-Fock")
ax2.plot(cut, from_charges(fitted), color=TEAL, lw=1.6, ls="--", label="fitted charges")
ax2.plot(cut, from_charges(CHARGES), color=ORANGE, lw=1.6, ls=":", label="TIP3P")
ax2.axhline(0, color=GRAY, lw=0.6)
ax2.set_ylim(-2.6, 2.6); ax2.set_xlim(cut[0], cut[-1])
ax2.set_xlabel("z along the symmetry axis (Å)"); ax2.set_ylabel("potential (V)")
ax2.legend(frameon=False, fontsize=9, loc="lower right")
plt.tight_layout(); plt.show()
```

- **Left**: the potential of the quantum molecule in its own plane, red where it is negative (the oxygen side, where the lone pairs are) and blue where it is positive (the hydrogen side). The dashed line is the edge of the molecule, the density 0.002 electrons per cubic bohr.
- **Right**: the same potential along the symmetry axis, with the potential of the three fitted charges and of TIP3P. Outside the shaded region, where a neighbor can be, three charges reproduce the cloud almost exactly. Inside the molecule they fail completely, and it does not matter.
- **The fitted charge on oxygen, $-0.80$, is nearly TIP3P's $-0.834$.** That is not a coincidence. Hartree-Fock in this basis exaggerates the polarity of water (dipole 2.2 D against the measured 1.85 D), and a molecule in the liquid really is more polar than one in the gas (Experiment 3). The exaggeration does the work of the missing polarization, which is why the charges of a widely used protein force field (AMBER) were fitted to Hartree-Fock potentials in exactly this basis.

## Experiment 2: one hydrogen bond, four ways

Two water molecules joined by one hydrogen bond, at oxygen-oxygen distance $R$. The donor points one O-H at the acceptor's oxygen. Each molecule can be quantum or classical:

- **QM, QM**: both in one Hartree-Fock calculation. This is the reference.
- **QM donor, MM acceptor** and **MM donor, QM acceptor**: one Hartree-Fock molecule in the field of three point charges, plus the Lennard-Jones term between the oxygens.
- **MM, MM**: nine Coulomb terms and the Lennard-Jones term. No quantum mechanics at all.

```{code-cell} python
E_ALONE = alone.e_tot                             # one quantum water by itself (hartree)

def hydrogen_bond(R, tilt=57.0):
    """Energy of the pair relative to two separate molecules (kcal/mol), four ways."""
    donor, acceptor = dimer(R, tilt)
    return [(hartree_fock(atoms_of(donor, acceptor)).e_tot - 2 * E_ALONE) * KCAL,
            (hartree_fock(atoms_of(donor), *point_charges([acceptor])).e_tot - E_ALONE) * KCAL + lennard_jones(R),
            (hartree_fock(atoms_of(acceptor), *point_charges([donor])).e_tot - E_ALONE) * KCAL + lennard_jones(R),
            coulomb(donor, acceptor) + lennard_jones(R)]

distances = np.array([2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0, 3.1, 3.2, 3.4, 3.7, 4.0, 4.5, 5.0, 6.0])
curves = np.array([hydrogen_bond(R) for R in distances]).T
```

```{code-cell} python
:tags: [hide-input]
names = ["QM, QM", "QM donor, MM acceptor", "MM donor, QM acceptor", "MM, MM"]
styles = [dict(color="k", lw=2.2), dict(color=TEAL, lw=1.8), dict(color=PURPLE, lw=1.8), dict(color=GRAY, lw=1.8, ls="--")]
fine = np.linspace(2.4, 6.0, 721)
fig, ax = plt.subplots(figsize=(6.2, 3.9))
print("                         deepest (kcal/mol)   at R (Å)")
for name, curve, style in zip(names, curves, styles):
    smooth = CubicSpline(distances, curve)(fine)
    ax.plot(fine, smooth, label=name, **style)
    print(f"{name:24s} {smooth.min():12.2f} {fine[smooth.argmin()]:14.2f}")
ax.axhline(0, color=GRAY, lw=0.6)
ax.set_ylim(-7, 3); ax.set_xlim(2.4, 6.0)
ax.set_xlabel("oxygen-oxygen distance R (Å)"); ax.set_ylabel("energy of the pair (kcal/mol)")
ax.legend(frameon=False, fontsize=9)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
plt.tight_layout(); plt.show()
```

- **All four agree beyond 4 Å.** At long range a hydrogen bond is two dipoles attracting, and Experiment 1 showed that point charges carry the dipole correctly.
- **All four give a hydrogen bond of 5 to 6 kcal/mol**, within about 1 kcal/mol of one another. The best calculations give 5.0 kcal/mol at 2.91 Å.
- **The mixed pairs bind a little more than the classical pair.** The quantum molecule responds to the charges next to it: its cloud shifts and the energy drops. Fixed charges cannot respond. Experiment 3 measures that response.
- **Where they differ is the short-range wall.** With a classical partner the minimum sits near 2.75 Å, with two quantum molecules at 3.0 Å. The wall is the Pauli principle, and the Lennard-Jones term only imitates it. TIP3P's wall was placed to give the right density of liquid water, where neighbors are 2.8 Å apart, and not to describe an isolated pair.
- **The lesson for any QM/MM calculation**: the charges do the long-range work reliably, while $\sigma$ and $\epsilon$ of the quantum atoms are adjustable parameters (task 1).

## Experiment 3: the surroundings polarize the molecule

Now one quantum water molecule with four classical neighbors, arranged as in ice: it gives two hydrogen bonds and takes two, with the oxygens 2.8 Å apart.

```{code-cell} python
center, shell = cage(R=2.8)
inside = hartree_fock(atoms_of(center), *point_charges(shell))

mu_alone = np.linalg.norm(alone.dip_moment(verbose=0))
mu_inside = np.linalg.norm(inside.dip_moment(verbose=0))
frozen = inside.energy_tot(dm=alone.make_rdm1())  # the cloud of the lone molecule, put in the field unchanged
print(f"dipole moment alone        {mu_alone:5.2f} D")
print(f"dipole moment in the cage  {mu_inside:5.2f} D    ({100 * (mu_inside / mu_alone - 1):.0f}% larger)")
print(f"\nenergy of the molecule in the field of its neighbors (kcal/mol)")
print(f"  cloud held as it was        {(frozen - E_ALONE) * KCAL:7.1f}")
print(f"  cloud allowed to respond    {(inside.e_tot - E_ALONE) * KCAL:7.1f}")
print(f"  gained by responding        {(inside.e_tot - frozen) * KCAL:7.1f}")
```

```{code-cell} python
:tags: [hide-input]
view = py3Dmol.view(width=460, height=330)
text = lambda waters: f"{3 * len(waters)}\n\n" + "\n".join(f"{s} {r[0]:.3f} {r[1]:.3f} {r[2]:.3f}" for s, r in atoms_of(*waters))
view.addModel(text([center]), "xyz")
view.setStyle({"model": 0}, {"stick": {"radius": 0.14}, "sphere": {"scale": 0.28}})
view.addModel(text(shell), "xyz")
view.setStyle({"model": 1}, {"stick": {"radius": 0.07, "color": GRAY}, "sphere": {"scale": 0.14, "color": GRAY}})
spot = lambda r: {"x": float(r[0]), "y": float(r[1]), "z": float(r[2])}
for neighbor in shell[:2]:                        # dashed lines: the four hydrogen bonds
    hydrogen = center[1:][np.argmin(np.linalg.norm(center[1:] - neighbor[0], axis=1))]
    view.addCylinder({"start": spot(hydrogen), "end": spot(neighbor[0]), "radius": 0.03, "dashed": True, "color": GRAY})
for neighbor in shell[2:]:
    hydrogen = neighbor[1:][np.argmin(np.linalg.norm(neighbor[1:], axis=1))]
    view.addCylinder({"start": spot(hydrogen), "end": spot(center[0]), "radius": 0.03, "dashed": True, "color": GRAY})
view.zoomTo(); view.rotate(-70, "x"); view.rotate(25, "y")
view.show()

span = np.linspace(-3.3, 3.3, 120)
U, W = np.meshgrid(span, span)
fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.5), sharey=True, constrained_layout=True)
for ax, (a, b), label in zip(axes, [(0, 2), (1, 2)], ["x (Å)", "y (Å)"]):
    plane = np.zeros((U.size, 3)); plane[:, a] = U.ravel(); plane[:, b] = W.ravel()
    shift = (density_on(inside, plane / A0) - density_on(alone, plane / A0)).reshape(U.shape)
    top = 0.012
    image = ax.contourf(U, W, np.clip(shift, -top, top), levels=np.linspace(-top, top, 25), cmap=CHANGE)
    other = 1 if a == 0 else 0                    # the coordinate out of this plane
    for symbol, r in atoms_of(center):
        if abs(r[other]) < 0.1:
            ax.text(r[a], r[b], symbol, ha="center", va="center", fontsize=10, fontweight="bold")
    for symbol, r in atoms_of(*shell):
        if abs(r[other]) < 0.1:
            ax.text(r[a], r[b], symbol, ha="center", va="center", fontsize=10, color=GRAY)
    ax.set_aspect("equal"); ax.set_xlabel(label)
axes[0].set_ylabel("z (Å)")
fig.colorbar(image, ax=axes, ticks=[-0.01, 0, 0.01], shrink=0.8, label="change of density (electrons per bohr$^3$)")
plt.show()
```

- **The picture**: the quantum molecule in colour at the center, its four classical neighbors in gray, hydrogen bonds dashed.
- **The dipole moment grows by a fifth**, from 2.2 D to 2.6 D. The neighbors' charges are arranged so that their field points along the molecule's own dipole, and the cloud gives way. Estimates for a molecule in ice or liquid water, which cannot be measured directly, run from 2.6 D to about 3 D.
- **The maps** show where the cloud went: teal is more electron density than in the lone molecule, red is less. Left, the plane of the molecule, with the oxygens of two neighbors in gray. Right, the plane of the two lone pairs, with the other two neighbors. Electrons leave the hydrogens, each of which faces the negative oxygen of a neighbor, and collect on the oxygen and on its lone-pair side, which faces the neighbors' positive hydrogens. The charge has moved along the dipole, so the dipole grows.
- **Responding is worth about 2 kcal/mol** on top of the 27 kcal/mol of the unchanged cloud. This energy is what a force field with fixed charges cannot have. TIP3P makes up for it by carrying a dipole of 2.35 D all the time, more than a gas molecule has and less than one in the liquid.

## Experiment 4: a solvent changes the colour of a molecule

Acetone absorbs weakly in the near ultraviolet, at about 4.5 eV (276 nm) in the vapor. The transition lifts an electron from the lone pair $n$ on the oxygen to the antibonding $\pi^*$ orbital of C=O, the two orbitals drawn in [A Molecular Playground](21-demo-molecular-playground.md). In water the band moves to higher energy by about 0.2 eV, to 265 nm. Excited states are computed as in [From a Bond to a Molecule](13-demo-bonds-and-molecules.md): Hartree-Fock for the ground state, then the best mixture of single excitations (`TDA`).

Two water molecules are placed by hand, each giving a hydrogen bond of length $d$ to the carbonyl oxygen, and the excitation is computed three ways: acetone alone, with the waters as point charges, and with the waters as quantum molecules.

```{code-cell} python
:tags: [hide-input]
ACETONE = [("C", (0, 0, 0)), ("O", (0, 0, 1.1922)), ("C", (0, 1.2880, -0.7951)), ("C", (0, -1.2880, -0.7951)),
           ("H", (0, 2.1336, -0.1216)), ("H", (0.8745, 1.3352, -1.4378)), ("H", (-0.8745, 1.3352, -1.4378)),
           ("H", (0, -2.1336, -0.1216)), ("H", (0.8745, -1.3352, -1.4378)), ("H", (-0.8745, -1.3352, -1.4378))]
OXYGEN = np.array(ACETONE[1][1])                  # Hartree-Fock structure; C=O along z, heavy atoms in the yz plane

def donors(d=1.9, angle=120.0, count=2):
    """Waters that each give one hydrogen bond of length d (angstrom) to the carbonyl oxygen, in the plane
    of the heavy atoms; `angle` is C=O...H in degrees."""
    t = np.radians(180 - angle)
    out = []
    for sign in (+1, -1)[:count]:
        along = np.array([0, sign * np.sin(t), np.cos(t)])
        across = np.array([0, -sign * np.cos(t), np.sin(t)])
        h_bonded = OXYGEN + d * along
        o_water = h_bonded + R_OH * along
        h_free = o_water + R_OH * (-np.cos(HOH) * along + np.sin(HOH) * across)
        out.append(np.array([o_water, h_bonded, h_free]))
    return out
```

```{code-cell} python
def excitation(atoms, positions=(), charges=()):
    """Energy (eV) of the lowest excited singlet state, and the ground-state calculation it started from."""
    mf = hartree_fock(atoms, positions, charges)
    td = tdscf.TDA(mf)
    td.nstates = 1
    return td.kernel()[0][0] * EV, mf

shell = donors(d=1.9)
E_gas, gas = excitation(ACETONE)
E_mm, in_mm = excitation(ACETONE, *point_charges(shell))
E_qm, in_qm = excitation(ACETONE + atoms_of(*shell))

print(f"acetone alone                    {E_gas:.2f} eV")
print(f"with two classical waters        {E_mm:.2f} eV   shift {E_mm - E_gas:+.2f} eV")
print(f"with two quantum waters          {E_qm:.2f} eV   shift {E_qm - E_gas:+.2f} eV")
print(f"basis functions: {in_mm.mol.nao} with classical waters, {in_qm.mol.nao} with quantum waters")
```

Why to higher energy? Compare the two orbitals with and without the waters, and ask how far the electron moves.

```{code-cell} python
n_occ = gas.mol.nelectron // 2
n, pi_star = n_occ - 1, n_occ                     # the lone pair is the HOMO, pi* the LUMO
z = gas.mol.intor("int1e_r")[2]                   # the operator z between basis functions (bohr)
z_of = lambda k: gas.mo_coeff[:, k] @ z @ gas.mo_coeff[:, k] * A0

print(f"mean position along C=O (carbon at 0, oxygen at {OXYGEN[2]:.2f} Å):")
print(f"   n {z_of(n):+.2f} Å      pi* {z_of(pi_star):+.2f} Å")
print(f"orbital energies shift when the classical waters arrive:")
print(f"   n {(in_mm.mo_energy[n] - gas.mo_energy[n]) * EV:+.2f} eV   pi* {(in_mm.mo_energy[pi_star] - gas.mo_energy[pi_star]) * EV:+.2f} eV")
print(f"dipole moment of acetone: {np.linalg.norm(gas.dip_moment(verbose=0)):.2f} D alone, {np.linalg.norm(in_mm.dip_moment(verbose=0)):.2f} D with the waters")
```

```{code-cell} python
:tags: [hide-input]
lengths = np.array([1.6, 1.9, 2.3, 2.8, 3.5, 4.5, 6.0])
shift_mm = [excitation(ACETONE, *point_charges(donors(d)))[0] - E_gas for d in lengths[[0, 2, 3, 4, 5, 6]]]
shift_mm = np.insert(shift_mm, 1, E_mm - E_gas)
E_far, _ = excitation(ACETONE + atoms_of(*donors(3.5)))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw=dict(width_ratios=[1, 1.25]))
def link(r1, r2, **style):
    """A line between two atoms in the yz plane, stopping short of the letters."""
    r1, r2 = np.array(r1, float), np.array(r2, float)
    gap = 0.24 * (r2 - r1) / np.linalg.norm(r2 - r1)
    ax1.plot(*np.array([r1 + gap, r2 - gap])[:, 1:].T, **style)

flat = [(symbol, r) for symbol, r in ACETONE if abs(r[0]) < 0.1]           # the atoms in the plane of the page
for symbol, r in flat:
    ax1.text(r[1], r[2], symbol, ha="center", va="center", fontsize=11, fontweight="bold")
for i, j in [(0, 1), (0, 2), (0, 3), (2, 4), (3, 5)]:
    link(flat[i][1], flat[j][1], color="k", lw=1.2)
for w in shell:
    for symbol, r in zip("OHH", w):
        ax1.text(r[1], r[2], symbol, ha="center", va="center", fontsize=11, color=TEAL)
    link(w[0], w[1], color=TEAL, lw=1.2); link(w[0], w[2], color=TEAL, lw=1.2)
    link(w[1], OXYGEN, color=GRAY, ls=":", lw=1.4)
ax1.text(1.05, 1.45, "d", color=GRAY, fontsize=11, style="italic")
ax1.set_xlim(-3.4, 3.4); ax1.set_ylim(-1.6, 4.1); ax1.set_aspect("equal"); ax1.axis("off")

smooth = np.linspace(1.6, 6.0, 200)
ax2.plot(smooth, CubicSpline(lengths, shift_mm)(smooth), color=TEAL, lw=1.8, label="classical waters")
ax2.plot(lengths, shift_mm, "o", color=TEAL, ms=4)
ax2.plot([1.9, 3.5], [E_qm - E_gas, E_far - E_gas], "s", color="k", ms=6, label="quantum waters")
ax2.axhline(0, color=GRAY, lw=0.6)
ax2.set_xlabel("hydrogen-bond length d (Å)"); ax2.set_ylabel("shift of the absorption (eV)")
ax2.legend(frameon=False, fontsize=9)
for side in ("top", "right"):
    ax2.spines[side].set_visible(False)
plt.tight_layout(); plt.show()
```

- **The absorption moves up by 0.37 eV with classical waters and by 0.39 eV with quantum ones.** Three point charges per water give the same answer as a full quantum treatment of it, and the calculation has 68 basis functions instead of 104. A thousand more classical waters would add almost nothing to the cost; a thousand quantum ones are out of the question.
- **Why up.** The excitation moves an electron about half an ångström along the bond, away from the oxygen: $n$ is centered on the oxygen side of the carbon (its mean position is pulled back by the part of it on the C-C bonds), $\pi^*$ on the other side. The hydrogen bonds hold on to electrons near the oxygen, so they lower $n$ by more than $\pi^*$. The ground state is stabilized more than the excited state, and the gap widens. A solvent shift is a measurement of how much the charge moves on excitation.
- **The size.** The measured shift from vapor to water is about 0.2 eV, half of what two hydrogen bonds of 1.9 Å give here and about what one gives: `excitation(ACETONE, *point_charges(donors(1.9, count=1)))` moves the band by 0.19 eV. In the liquid the hydrogen bonds form and break, and on average acetone holds fewer than two. A real QM/MM calculation takes thousands of arrangements of the solvent from a simulation and averages over them.
- **The absolute energy**, 5.3 eV, is too high by 0.8 eV: this is the simplest excited-state method. The *difference* between two environments is much more reliable than either number, because the error is nearly the same in both.
- **The same recipe** with a protein in place of the water explains how one chromophore, retinal, gives the eye three pigments of different colour: the protein around it differs, and with it the field at the chromophore. An enzyme's active site is treated the same way, with the reacting atoms quantum and thousands of protein and water atoms classical.

## Your turn

1. **Tune the wall.** In Experiment 2 the pair with a classical acceptor binds at too short a distance. Change `SIGMA` (and nothing else) until the minimum of the teal curve sits where the black one does, near 3.0 Å. How deep is the well then, and which parameter would you change next? This is how the parameters of quantum atoms are chosen for QM/MM.
2. **Lone pairs.** Compute `hydrogen_bond(2.9, tilt)` for `tilt` = 0, 30, 57 and 90 degrees. At 0 the acceptor lies flat, its dipole pointing straight away from the donor; near 57 one of its lone pairs points at the donor. Which arrangement does the quantum pair prefer, and which the classical pair? What is missing from a model with three charges?
3. **A better basis.** Compute the dipole moment of the central molecule alone, `hartree_fock(atoms_of(center), basis="aug-cc-pvdz")`, and in the cage, `hartree_fock(atoms_of(center), *point_charges(shell), basis="aug-cc-pvdz")`. The measured value for a lone molecule is 1.85 D. Which of the two numbers depends more on the basis? A larger basis lets the cloud give way more easily: how does that show?
4. **One charge.** Put a single positive charge on the C=O axis, 3 Å beyond the oxygen: `excitation(ACETONE, [[0, 0, OXYGEN[2] + 3]], [+1])`. Which way does the absorption move, and how far? Then put the same charge 3 Å beyond the carbon side, at `[0, 0, -3.8]`. Explain both with the direction in which the electron moves.
5. **Charges from other methods.** Run `fit_charges(hartree_fock(atoms_of(one), basis=b))` for `b` = `"3-21g"` and `"aug-cc-pvtz"`, and compute the dipole of each set with `dipole_of`. Which set is closest to the measured dipole of a gas molecule? Why might a force field for liquid water still prefer the charges of `6-31g*`?
