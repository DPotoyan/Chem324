---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: From a Bond to a Molecule

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-bonds-and-molecules.ipynb)





```{code-cell} python
import os, tempfile
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pyscf import gto, scf, fci, mp, tdscf

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
A0 = 0.529177                                     # one bohr in angstrom
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
SIGNS = LinearSegmentedColormap.from_list("signs", [ORANGE, "white", TEAL])    # negative, zero, positive
```

:::{note} **What this lab does**

- Lectures [7.3](../ch07/03-chemical-bond.md) and [7.4](../ch07/04-molecular-orbitals.md) explained bonds with two-level problems and Hückel matrices. Here the same molecules are computed from first principles with [PySCF](https://pyscf.org/), and each experiment tests one statement of those lectures.
- **Experiment 1**: pull H$_2$ apart. One determinant fails, and the way it fails is instructive.
- **Experiment 2**: two argon atoms. An attraction that Hartree-Fock cannot see at all.
- **Experiment 3**: oxygen. Two unpaired electrons, and bond lengths that follow the bond order.
- **Experiment 4**: polyenes. A longer chain absorbs at a longer wavelength.
- **Experiment 5**: benzene. The $\pi$ orbitals of Hückel theory, found among the orbitals of a full calculation.
- **Your turn**: six short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. [Atoms with Hartree-Fock](11-demo-hartree-fock.md) introduces the three choices behind every calculation: the atoms, the basis and the method.

## Experiment 1: pull a bond apart

Three descriptions of H$_2$ at every bond length $R$:

- **RHF**: one determinant, both electrons in the same bonding orbital $\sigma$.
- **UHF**: one determinant, but each spin may take its own orbital.
- **FCI**, full configuration interaction: every determinant the basis allows. For two electrons this is the exact answer in the basis.

```{code-cell} python
def h2(R):
    """H2 at bond length R (angstrom): energies of RHF, UHF and FCI, and <S^2> of UHF."""
    mol = gto.M(atom=f"H 0 0 0; H 0 0 {R}", basis="cc-pvtz", verbose=0)
    rhf = scf.RHF(mol).run()
    exact = fci.FCI(rhf).kernel()[0]

    uhf = scf.UHF(mol)
    dm = uhf.get_init_guess(key="atom")           # starting guess: spin up on atom A, spin down on atom B
    (a0, a1), (b0, b1) = [s[2:] for s in mol.aoslice_by_atom()]
    dm[0][b0:b1, :] = 0; dm[0][:, b0:b1] = 0
    dm[1][a0:a1, :] = 0; dm[1][:, a0:a1] = 0
    uhf.kernel(dm)
    return rhf.e_tot, uhf.e_tot, exact, uhf.spin_square()[0]

R = np.linspace(0.4, 4.0, 37)
E_rhf, E_uhf, E_fci, S2 = np.array([h2(r) for r in R]).T

atoms = 2 * scf.UHF(gto.M(atom="H", basis="cc-pvtz", spin=1, verbose=0)).run().e_tot   # two separate atoms
```

```{code-cell} python
:tags: [hide-input]

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.3), gridspec_kw={"width_ratios": [1.5, 1]})
ax.plot(R, (E_rhf - atoms) * EV, color=ORANGE, lw=2, label="RHF")
ax.plot(R, (E_uhf - atoms) * EV, color=TEAL, lw=2, ls="--", label="UHF")
ax.plot(R, (E_fci - atoms) * EV, color="k", lw=2, label="exact (FCI)")
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_ylim(-5.2, 7)
ax.set_xlabel("R (Å)")
ax.set_ylabel("energy relative to two atoms (eV)")
ax.legend(frameon=False)
ax2.plot(R, S2, color=TEAL, lw=2, ls="--")
ax2.set_xlabel("R (Å)")
ax2.set_ylabel(r"$\langle S^2\rangle/\hbar^2$ of UHF")
ax2.set_ylim(-0.05, 1.1)
for a in (ax, ax2):
    a.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

```{code-cell} python
k = np.argmin(E_fci)
print(f"exact:  minimum at {R[k]:.2f} angstrom, depth {(atoms - E_fci[k]) * EV:.2f} eV   (measured 0.74 angstrom, 4.75 eV)")
print(f"RHF:    depth {(atoms - E_rhf.min()) * EV:.2f} eV, and at R = 4 angstrom {(E_rhf[-1] - atoms) * EV:+.2f} eV")
print(f"UHF leaves RHF near R = {R[np.argmax(E_rhf - E_uhf > 1e-5)]:.1f} angstrom")
```

- **Near the minimum** one determinant does well: the bond length is right and the well is about 1 eV too shallow. That 1 eV is correlation energy.
- **RHF climbs far above two atoms.** With both electrons in $\sigma = 1s_A + 1s_B$, half of the wavefunction puts both electrons on the same atom, H$^+$H$^-$, at every distance (Lecture 7.3).
- **UHF lets go.** Beyond about 1.3 Å it puts spin up on one atom and spin down on the other, and the energy goes to that of two atoms.
- **The price**: $\langle S^2\rangle$ rises from 0 to 1. A singlet has $\langle S^2\rangle = 0$ and a triplet $2\hbar^2$, so this determinant is half singlet and half triplet. The exact state stays a singlet at every $R$ and needs two determinants to do it.

## Experiment 2: an attraction Hartree-Fock cannot see

Two argon atoms have filled shells: bonding and antibonding orbitals are both full, and the bond order is zero. Yet argon condenses to a liquid. MP2 is the second-order perturbation theory of [Lecture 6.2](../ch06/02-perturbation-theory.md), with Hartree-Fock as the solved problem.

```{code-cell} python
def ar2(R):
    """Two argon atoms R angstrom apart: Hartree-Fock and MP2 energies."""
    mol = gto.M(atom=f"Ar 0 0 0; Ar 0 0 {R}", basis="aug-cc-pvdz", verbose=0)
    mf = scf.RHF(mol).run()
    return mf.e_tot, mp.MP2(mf).run().e_tot

R_ar = np.array([3.2, 3.4, 3.6, 3.8, 4.0, 4.25, 4.5, 5.0, 5.5, 6.0])
far = np.array(ar2(20.0))                         # two atoms that do not feel each other
curve = (np.array([ar2(r) for r in R_ar]) - far) * EV * 1000      # meV
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(R_ar, curve[:, 0], "s-", color=ORANGE, label="Hartree-Fock")
ax.plot(R_ar, curve[:, 1], "o-", color=TEAL, label="MP2")
ax.plot(3.76, -12.3, "*", color="k", ms=12, label="measured minimum")
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_ylim(-18, 40)
ax.set_xlabel("R (Å)")
ax.set_ylabel("energy relative to two atoms (meV)")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Hartree-Fock: repulsion only.** Each atom feels the average cloud of the other, and the average cloud of a round atom has no field outside it.
- **MP2: a well of about 12 meV near 3.8 Å**, a thousand times weaker than a chemical bond. The measured well is 12.3 meV deep at 3.76 Å.
- **The attraction is correlation and nothing else**: the electrons of one atom move in step with those of the other. This is the dispersion force of Lecture 6.2, Problem 7, a second-order energy that falls as $1/R^6$.
- The close match of the depth is partly luck. A basis this small makes two errors of opposite sign.

## Experiment 3: oxygen, a molecule with two unpaired electrons

Lecture 7.4 filled the molecular orbitals of O$_2$ and ended with two electrons in two degenerate $\pi^*$ orbitals. Hund's rule then says: parallel spins.

```{code-cell} python
def o2(R, charge=0, spin=2):
    """O2 or one of its ions at bond length R (angstrom), with `spin` unpaired electrons."""
    mol = gto.M(atom=f"O 0 0 0; O 0 0 {R}", basis="cc-pvdz", charge=charge, spin=spin, verbose=0)
    mf = scf.UHF(mol).run()
    if not mf.converged:
        mf = mf.newton().run()
    return mf.e_tot

unpaired, paired = o2(1.208, spin=2), o2(1.208, spin=0)
print(f"two unpaired electrons lie {(paired - unpaired) * EV:.2f} eV below all paired")
```

- **The triplet is the ground state**, so liquid oxygen is pulled into a magnet. The measured gap to the lowest singlet is 0.98 eV.
- Hartree-Fock gives the right sign and twice the size: one determinant with both electrons in the same $\pi^*$ orbital is a poor singlet.

Adding or removing an electron changes the filling of $\pi^*$, an antibonding orbital, and with it the bond order:

```{code-cell} python
species = {"O2+": (1, 1, 2.5, 1.116), "O2": (0, 2, 2.0, 1.208), "O2-": (-1, 1, 1.5, 1.35)}
R_o = np.linspace(1.00, 1.45, 10)
fine = np.linspace(1.00, 1.45, 901)

curves = {}
print("        bond order   R computed   R measured   (angstrom)")
for name, (charge, spin, order, R_meas) in species.items():
    E = np.array([o2(r, charge, spin) for r in R_o])
    fit = np.polynomial.Polynomial.fit(R_o, E, 4)(fine)       # a smooth curve through the ten points
    curves[name] = (fit - fit.min()) * EV
    print(f"{name:5s} {order:10.1f} {fine[np.argmin(fit)]:12.3f} {R_meas:12.3f}")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.6))
for (name, c), color in zip(curves.items(), (ORANGE, "k", TEAL)):
    ax.plot(fine, c, color=color, lw=2, label=name.replace("2", "$_2$").replace("+", "$^+$").replace("-", "$^-$"))
    ax.plot(fine[np.argmin(c)], 0, "o", color=color)
ax.set_ylim(-0.1, 2.5)
ax.set_xlabel("R (Å)")
ax.set_ylabel("energy above each minimum (eV)")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Each electron added to $\pi^*$ lengthens the bond** by about 0.1 Å, as the bond orders 2.5, 2 and 1.5 predict.
- Hartree-Fock bonds come out about 0.05 Å too short. Correlation puts some electron density into antibonding orbitals, which stretches every bond a little.

## Experiment 4: a longer chain, a longer wavelength

In Hückel theory the HOMO-LUMO gap of a chain of $N$ carbons shrinks as $4|\beta|\sin\frac{\pi}{2(N + 1)}$ (Lecture 7.4). Here the chains are built atom by atom and their absorption is computed.

```{code-cell} python
:tags: [hide-input]

def polyene(n):
    """Atoms of an all-trans polyene with n double bonds, flat in the xy plane (angstrom)."""
    bonds = [1.34 if k % 2 == 0 else 1.46 for k in range(2 * n - 1)]      # C=C, C-C, C=C, ...
    tilt = np.deg2rad((180 - 124) / 2)                                    # C-C-C angle of 124 degrees
    C = [np.zeros(2)]
    for k, length in enumerate(bonds):                                    # a zigzag along x
        C.append(C[-1] + length * np.array([np.cos(tilt), np.sin(tilt) * (-1)**k]))
    C = np.array(C)
    atoms = [("C", (x, y, 0.0)) for x, y in C]
    turn = lambda v, deg: np.array([[np.cos(np.deg2rad(deg)), -np.sin(np.deg2rad(deg))],
                                    [np.sin(np.deg2rad(deg)), np.cos(np.deg2rad(deg))]]) @ v
    for i in range(len(C)):
        to_neighbors = [(C[j] - C[i]) / np.linalg.norm(C[j] - C[i]) for j in (i - 1, i + 1) if 0 <= j < len(C)]
        if len(to_neighbors) == 2:                                        # inner carbon: one H pointing away
            away = -(to_neighbors[0] + to_neighbors[1])
            directions = [away / np.linalg.norm(away)]
        else:                                                             # end carbon: two H at +-120 degrees
            directions = [turn(to_neighbors[0], 120), turn(to_neighbors[0], -120)]
        atoms += [("H", (*(C[i] + 1.09 * d), 0.0)) for d in directions]
    return atoms
```

The function `polyene(n)` above returns the atoms of a chain with `n` double bonds: ethylene, butadiene, hexatriene, octatetraene. For each chain: Hartree-Fock, then the excited states built from single excitations out of the Hartree-Fock determinant (`TDA`). Mixing determinants to find the best excited states is the linear variational method of [Lecture 6.1](../ch06/01-variational-method.md).

```{code-cell} python
measured_nm = {1: 165, 2: 217, 3: 258}            # ethylene, butadiene, hexatriene

gap, excitation = {}, {}
print("double bonds   HOMO-LUMO gap   excitation   wavelength   measured")
for n in (1, 2, 3, 4):
    mol = gto.M(atom=polyene(n), basis="6-31g", verbose=0)
    mf = scf.RHF(mol).run()
    homo = mol.nelectron // 2 - 1
    gap[n] = (mf.mo_energy[homo + 1] - mf.mo_energy[homo]) * EV
    td = tdscf.TDA(mf).run(nstates=3)
    bright = np.argmax(td.oscillator_strength())  # the excited state that absorbs most strongly
    excitation[n] = td.e[bright] * EV
    print(f"{n:7d} {gap[n]:16.2f} eV {excitation[n]:9.2f} eV {1239.84 / excitation[n]:9.0f} nm"
          + (f" {measured_nm[n]:9d} nm" if n in measured_nm else ""))
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.6))
ns = list(gap)
ax.plot(ns, [gap[n] for n in ns], "^--", color=GRAY, label="HOMO-LUMO gap")
ax.plot(ns, [excitation[n] for n in ns], "s-", color=ORANGE, label="computed excitation")
ax.plot(list(measured_nm), [1239.84 / w for w in measured_nm.values()], "o-", color="k", label="measured")
ax.set_xticks(ns)
ax.set_xlabel("number of double bonds")
ax.set_ylabel("energy (eV)")
ax.set_ylim(0, 16)
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The trend of Hückel theory survives**: each added double bond lowers the excitation energy, by less each time.
- **The orbital gap is not the photon energy.** It is nearly twice too large: an empty Hartree-Fock orbital is computed for an extra electron, which feels all the others. A promoted electron leaves a hole behind and is attracted to it.
- **The computed excitations are about 1.1 eV too high.** Single excitations in a small basis leave out most of the correlation, which lowers the excited state more than the ground state.

Do the orbitals look like Hückel's? In the smallest basis, `sto-3g`, every carbon has exactly one $2p_z$ function, so the $\pi$ orbitals of butadiene are four numbers each:

```{code-cell} python
mol = gto.M(atom=polyene(2), basis="sto-3g", verbose=0)
mf = scf.RHF(mol).run()
pz = [i for i, label in enumerate(mol.ao_labels()) if "2pz" in label]     # one per carbon, in chain order

for i in range(mol.nelectron // 2):
    c = mf.mo_coeff[pz, i]
    if np.isclose((c**2).sum(), (mf.mo_coeff[:, i]**2).sum()):            # built from p_z functions only
        print(f"pi orbital at {mf.mo_energy[i] * EV:7.2f} eV:", np.round(c / np.linalg.norm(c), 3))
print("Hückel:                       [0.372 0.602 0.602 0.372] and [0.602 0.372 -0.372 -0.602]")
```

- **Same nodes, same pattern**: no sign change in the lower orbital, one in the upper (an overall sign is free).
- The weights differ a little. Hückel theory gives every bond the same $\beta$; here the double bonds are shorter than the single bond between them, so the lower orbital leans toward the inner carbons less than Hückel's does.

## Experiment 5: benzene in three dimensions

A full calculation on benzene has 21 filled orbitals. The six $\pi$ orbitals of Hückel theory are among them, and they can be picked out by one property: they are built from $p_z$ functions only.

```{code-cell} python
ring = []
for k in range(6):
    a = np.pi * k / 3
    ring += [("C", (1.397 * np.cos(a), 1.397 * np.sin(a), 0)), ("H", (2.481 * np.cos(a), 2.481 * np.sin(a), 0))]

benzene = gto.M(atom=ring, basis="6-31g", verbose=0)
mf = scf.RHF(benzene).run()

pz = [i for i, label in enumerate(benzene.ao_labels()) if "pz" in label]
share = (mf.mo_coeff[pz]**2).sum(axis=0) / (mf.mo_coeff**2).sum(axis=0)
pi = np.where(share > 0.99)[0][:6]                # the six lowest pi orbitals

for i in pi:
    print(f"orbital {i:2d}   {mf.mo_energy[i] * EV:7.2f} eV   {'filled' if mf.mo_occ[i] > 0 else 'empty'}")
```

- **The Hückel pattern 1, 2, 2, 1**: one orbital, a degenerate pair, a second pair, one orbital. Three are filled.
- The $\pi$ orbitals are not six neighbors in the list: $\sigma$ orbitals lie between them.

An orbital is a function, and PySCF evaluates it at any set of points. Here are the six $\pi$ orbitals on a plane 0.5 Å above the ring (the orbitals vanish in the plane of the ring itself):

```{code-cell} python
:tags: [hide-input]

g = np.linspace(-3.6, 3.6, 121)                                   # angstrom
X, Y = np.meshgrid(g, g)
points = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, 0.5)]) / A0     # PySCF wants bohr
values = benzene.eval_gto("GTOval", points) @ mf.mo_coeff[:, pi]  # every basis function at every point

fig, axes = plt.subplots(1, 6, figsize=(8.4, 1.9))
top = np.abs(values).max()
for ax, i, v in zip(axes, pi, values.T):
    v = v * np.sign(v[np.argmax(np.abs(v))])                      # the overall sign is free: make the largest lobe positive
    ax.contourf(X, Y, v.reshape(X.shape), levels=np.linspace(-top, top, 14), cmap=SIGNS)
    ax.plot(*np.array([xyz[:2] for s, xyz in ring if s == "C"] + [ring[0][1][:2]]).T, color="k", lw=0.8)
    ax.set_title(f"{mf.mo_energy[i] * EV:.1f} eV", fontsize=9)
    ax.set_aspect("equal")
    ax.axis("off")
plt.tight_layout()
plt.show()
```

- **Count the nodal lines**: none, one, one, two, two, three, the same sequence as the Hückel orbitals of Lecture 7.4.

The same orbital in three dimensions. Drag to turn it; teal is positive, orange negative:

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

show_orbital(benzene, mf.mo_coeff[:, pi[1]]).show()
```

To do the same for a molecule of your own choice, go on to [A Molecular Playground](21-demo-molecular-playground.md): it builds a structure from one line of text and shows the orbitals, the charges and the infrared spectrum.

## Your turn

1. **The smallest basis.** Rerun Experiment 1 with `basis="sto-3g"`: two basis functions, the calculation of Lecture 7.3. What changes in the depth and position of the minimum? What does not change about the three curves?
2. **A bond that vibrates.** From the exact curve of Experiment 1, estimate the vibrational wavenumber of H$_2$ (fit a parabola to the points near the minimum, or use the grid method of [Spectra from First Principles](14-demo-spectra.md)). Then find $D_0 = D_e - \frac{1}{2}hc\tilde{\nu}$. Measured: 4401 cm$^{-1}$ and 4.48 eV.
3. **Neon.** Repeat Experiment 2 for two neon atoms, with distances from 2.6 to 5 Å. The measured well is 3.6 meV deep at 3.09 Å. Why is it so much weaker than argon's? Think of the polarizability of Lecture 6.2.
4. **Nitrogen is not a magnet.** Adapt the function `o2` to N$_2$ (bond length 1.098 Å) and compare `spin=0` with `spin=2`. Which is lower now, and by how much? Explain the difference from oxygen with the orbital diagrams of Lecture 7.4.
5. **A chain of five.** Add `n = 5` to Experiment 4 (it takes a little longer). By how much does the wavelength grow? Estimate from your numbers how many double bonds a molecule needs to absorb visible light, and compare with $\beta$-carotene (11 double bonds, 450 nm).
6. **The other orbitals of benzene.** Change `pi[1]` in the last cell to see the other five $\pi$ orbitals, then pick a $\sigma$ orbital (any index not in `pi`, for instance 17). How do you tell $\sigma$ from $\pi$ at a glance?
