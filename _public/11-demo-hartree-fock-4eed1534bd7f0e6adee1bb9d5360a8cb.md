---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: Atoms with Hartree-Fock

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-hartree-fock.ipynb)




```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from scipy.linalg import eigh
from pyscf import gto, scf, cc

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
```

:::{note} **What this lab does**

- [Lecture 7.2](../ch07/02-hartree-fock.md) ended with the matrix equation $\mathbf{F}\mathbf{c} = \varepsilon\,\mathbf{S}\mathbf{c}$, solved again and again until the orbitals stop changing. [PySCF](https://pyscf.org/) is a quantum chemistry program, written in Python, that does this for any atom or molecule.
- **A calculation in four lines**: helium, and a check that the program solves the equation of the lecture.
- **Experiment 1**: the ionization energies of hydrogen to argon. The sawtooth of [Lecture 7.1](../ch07/01-multi-electron-atoms.md) comes out of the calculation.
- **Experiment 2**: two errors, the basis and the method. More basis functions remove the first and never the second.
- **Experiment 3**: orbital energies against photoelectron spectra, for water and for nitrogen.
- **Experiment 4**: the chemical shift. One kind of orbital, carbon $1s$, in four surroundings.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. Every cell below takes a few seconds.

## A calculation in four lines

A calculation needs three choices: the **atoms**, the **basis functions** and the **method**.

```{code-cell} python
mol = gto.M(atom="He", basis="cc-pvqz", verbose=0)    # the atom and its basis functions
mf = scf.RHF(mol).run()                               # Hartree-Fock: the self-consistent field loop

print(f"basis functions        {mol.nao}")
print(f"energy of the atom     {mf.e_tot * EV:8.2f} eV")
print(f"orbital energy of 1s   {mf.mo_energy[0] * EV:8.2f} eV")
```

- `gto` stands for Gaussian-type orbitals: the basis functions $f_\mu$ are Gaussians centered on the nucleus, as in [Lecture 6.1](../ch06/01-variational-method.md). The name `cc-pvqz` picks a published set of them.
- `RHF` is restricted Hartree-Fock: the two spins share one set of orbitals.
- PySCF works in atomic units. One hartree is $E_h = 27.2114$ eV.
- Lecture 7.2 solved the same atom on a radial grid and found $-77.86$ eV and $\varepsilon_{1s} = -24.97$ eV. The two calculations agree to 0.01 eV.

Nothing is hidden. The program hands over its matrices, and one call to `eigh` gives back its orbital energies:

```{code-cell} python
F, S = mf.get_fock(), mf.get_ovlp()               # the matrices of F c = eps S c
eps, C = eigh(F, S)

print("eigh(F, S):", np.round(eps[:3] * EV, 3))
print("PySCF     :", np.round(mf.mo_energy[:3] * EV, 3))
```

## Experiment 1: ionization energies across three rows

Lecture 7.1 read the measured ionization energies of the atoms as evidence for shells, shielding and Hund's rule. Here they are computed. The ionization energy is found in two ways:

- **Energy difference**: one calculation for the atom, one for the ion, $I = E(\text{ion}) - E(\text{atom})$.
- **Koopmans' theorem**: minus the energy of the highest filled orbital of the atom, $I \approx -\varepsilon_{\text{HOMO}}$. One calculation, and the orbitals of the ion are assumed to be those of the atom.

Atoms with unpaired electrons need `UHF`, unrestricted Hartree-Fock, where the two spins have their own orbitals. The number of unpaired electrons comes from Hund's rule.

```{code-cell} python
symbols  = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar".split()
unpaired = [1, 0, 1, 0, 1, 2, 3, 2, 1, 0, 1, 0, 1, 2, 3, 2, 1, 0]        # Hund's rule
measured = [13.598, 24.587, 5.392, 9.323, 8.298, 11.260, 14.534, 13.618, 17.423, 21.565,
            5.139, 7.646, 5.986, 8.152, 10.487, 10.360, 12.968, 15.760]  # eV

def atom(symbol, charge, spin):
    """Unrestricted Hartree-Fock for an atom or ion with `spin` unpaired electrons."""
    mol = gto.M(atom=symbol, basis="cc-pvtz", charge=charge, spin=spin, verbose=0)
    mf = scf.UHF(mol).run()
    if not mf.converged:                          # a slower, sturdier solver
        mf = mf.newton().run()
    return mf

difference, koopmans = [], []
for Z, symbol in enumerate(symbols, start=1):
    neutral = atom(symbol, 0, unpaired[Z - 1])
    # the ion has the electrons, and the unpaired count, of the atom before it
    E_ion = 0.0 if Z == 1 else atom(symbol, 1, unpaired[Z - 2]).e_tot
    difference.append((E_ion - neutral.e_tot) * EV)
    filled = np.concatenate([e[occ > 0] for e, occ in zip(neutral.mo_energy, neutral.mo_occ)])
    koopmans.append(-filled.max() * EV)
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(7.2, 3.6))
Z = np.arange(1, 19)
ax.plot(Z, measured, "o-", color="k", lw=1.5, label="measured")
ax.plot(Z, difference, "s-", color=ORANGE, lw=1.5, ms=5, label="Hartree-Fock, energy difference")
ax.plot(Z, koopmans, "^--", color=TEAL, lw=1.2, ms=5, label=r"Hartree-Fock, $-\varepsilon_{\rm HOMO}$")
ax.set_xticks(Z, symbols)
ax.set_ylabel("ionization energy (eV)")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.show()
```

```{code-cell} python
print("        difference   Koopmans   measured   (eV)")
for s in ["He", "Be", "N", "O", "Ne", "Ar"]:
    k = symbols.index(s)
    print(f"{s:4s} {difference[k]:11.2f} {koopmans[k]:10.2f} {measured[k]:10.2f}")
```

- **The sawtooth is there.** The rise along each row, the fall after each noble gas, and the two dips inside a row (boron and oxygen, aluminum and sulfur) all come from one equation and a list of nuclear charges.
- **The energy difference comes out too small**, by up to 2 eV. The atom has one more electron than the ion, so it has more correlation energy, and Hartree-Fock leaves all of it out.
- **Koopmans' theorem** makes two errors of opposite sign. Frozen orbitals make the ion too high, the missing correlation makes the atom too high. They partly cancel.

## Experiment 2: two errors, the basis and the method

A Hartree-Fock energy in a finite basis is wrong for two reasons: too few basis functions, and one determinant. The family `cc-pvdz`, `cc-pvtz`, `cc-pvqz`, `cc-pv5z` adds functions step by step. Coupled cluster, `CCSD(T)`, is a method beyond Hartree-Fock that mixes in other determinants; for two electrons it is exact in the given basis.

```{code-cell} python
exact = {"He": -2.90372, "Ne": -128.9376}                   # hartree
series = ["cc-pvdz", "cc-pvtz", "cc-pvqz", "cc-pv5z"]

error = {}
for symbol in exact:
    for basis in series:
        mol = gto.M(atom=symbol, basis=basis, verbose=0)
        mf = scf.RHF(mol).run()
        mycc = cc.CCSD(mf).run()
        E_cc = mycc.e_tot + mycc.ccsd_t()                   # the (T) part is added at the end
        error[symbol, basis] = (mol.nao, (mf.e_tot - exact[symbol]) * EV, (E_cc - exact[symbol]) * EV)
        print(f"{symbol} {basis:8s} {mol.nao:3d} functions   Hartree-Fock {error[symbol, basis][1]:6.2f} eV"
              f"   coupled cluster {error[symbol, basis][2]:6.2f} eV above exact")
```

```{code-cell} python
:tags: [hide-input]

fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4))
for ax, symbol in zip(axes, exact):
    n = [error[symbol, b][0] for b in series]
    ax.plot(n, [error[symbol, b][1] for b in series], "s-", color=ORANGE, label="Hartree-Fock")
    ax.plot(n, [error[symbol, b][2] for b in series], "o-", color=TEAL, label="coupled cluster")
    ax.axhline(0, color="k", lw=1)
    ax.set_xlabel("basis functions")
    ax.set_title(symbol, loc="left")
    ax.set_ylim(bottom=-0.05 * error[symbol, series[0]][1])
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("energy above exact (eV)")
axes[0].legend(frameon=False)
plt.tight_layout()
plt.show()
```

- **Hartree-Fock levels off** above the exact energy: 1.14 eV for helium, 10.6 eV for neon. What is left is the correlation energy of Lecture 7.2, and no basis removes it.
- **Coupled cluster keeps falling** with every step of the basis, slowly. Describing two electrons that avoid each other takes many functions.
- **The price**: with $N$ basis functions, Hartree-Fock costs about $N^4$ and CCSD(T) about $N^7$. Every calculation is a choice of how much of each error to pay for.

## Experiment 3: orbital energies against photoelectron spectra

A photoelectron spectrum measures the energy needed to remove an electron from each orbital of a molecule (Lecture 7.2). Koopmans' theorem predicts every band from one calculation.

```{code-cell} python
water = gto.M(atom="O 0 0 0.1173; H 0 0.7572 -0.4692; H 0 -0.7572 -0.4692", basis="cc-pvtz", verbose=0)
mf = scf.RHF(water).run()

names = ["1a1 (O 1s)", "2a1", "1b2", "3a1", "1b1"]
bands = [539.9, 32.2, 18.5, 14.7, 12.6]                     # measured, eV
print("orbital        Koopmans   measured   (eV)")
for name, e, band in zip(names, mf.mo_energy, bands):
    print(f"{name:12s} {-e * EV:10.1f} {band:10.1f}")
```

- **Five filled orbitals, five bands**, in the right order. The valence values are 1 to 4 eV too large and the $1s$ value 19 eV too large: frozen orbitals cost most where the hole is deepest.
- **Three different valence bands** at 12.6, 14.7 and 18.5 eV, not one "lone pair" band and one "bond" band. The electrons of water occupy orbitals spread over the whole molecule ([Lecture 7.4](../ch07/04-molecular-orbitals.md)).

Nitrogen is the classic case where the theorem gets the order wrong:

```{code-cell} python
n2 = gto.M(atom="N 0 0 0; N 0 0 1.0977", basis="cc-pvtz", symmetry=True, verbose=0)
mf = scf.RHF(n2).run()

from pyscf import symm
labels = symm.label_orb_symm(n2, n2.irrep_name, n2.symm_orb, mf.mo_coeff)
for label, e in list(zip(labels, mf.mo_energy))[2:7]:
    print(f"{label:6s} {-e * EV:7.2f} eV")
print("measured: 15.58 (sigma_g), 16.93 (pi_u), 18.75 (sigma_u) eV")
```

- PySCF's labels: `A1g` is $\sigma_g$, `A1u` is $\sigma_u$, and the pair `E1ux`, `E1uy` is $\pi_u$.
- **Hartree-Fock puts $\pi_u$ on top**, 0.6 eV above $\sigma_g$. The spectrum says the reverse: the first electron to leave comes from $\sigma_g$, as in the diagram of Lecture 7.4.
- Relaxation and correlation differ from one orbital to the next. When two levels lie within 1 eV, orbital energies cannot settle their order.

## Experiment 4: the chemical shift

Lecture 7.2 showed the carbon $1s$ spectrum of ethyl trifluoroacetate, CF$_3$COOCH$_2$CH$_3$: four carbons, four peaks. A $1s$ orbital hardly takes part in bonding, yet its energy reports on the neighbors of its atom.

```{code-cell} python
geometry = """
F    3.0312   1.1540  -1.3332
C    2.3382   0.4971  -0.3608
F    3.0666  -0.6176  -0.0637
F    2.3921   1.2917   0.7467
C    0.9029   0.1645  -0.7660
O    0.3610   0.4959  -1.8166
O    0.2814  -0.5574   0.2210
C   -1.0795  -0.9367  -0.0341
C   -2.0212   0.1715   0.3977
H   -1.2280  -1.2035  -1.0866
H   -1.2761  -1.8376   0.5564
H   -1.8608   0.4235   1.4511
H   -3.0636  -0.1304   0.2618
H   -1.8440   1.0850  -0.1786
"""
ester = gto.M(atom=geometry, basis="6-31g", verbose=0)       # coordinates in angstrom
mf = scf.RHF(ester).run()
```

```{code-cell} python
import py3Dmol

view = py3Dmol.view(width=460, height=300)
view.addModel(ester.tostring(format="xyz"), "xyz")
view.setStyle({"stick": {}, "sphere": {"radius": 0.4}})
view.zoomTo()
view.show()
```

The nine lowest orbitals are the $1s$ orbitals of the heavy atoms: three on fluorine, two on oxygen, then four on carbon. To find which carbon each belongs to, ask how much of the orbital sits on each atom:

```{code-cell} python
S, C = mf.get_ovlp(), mf.mo_coeff
carbons = {1: "CF3", 4: "C=O", 7: "CH2", 8: "CH3"}          # position of each carbon in the list of atoms

binding = {}
for i in range(5, 9):                                       # the four carbon 1s orbitals
    share = C[:, i] * (S @ C[:, i])                         # share of orbital i on each basis function
    per_atom = [share[a:b].sum() for *_, a, b in ester.aoslice_by_atom()]
    binding[carbons[int(np.argmax(per_atom))]] = -mf.mo_energy[i] * EV

measured_shift = {"CF3": 7.42, "C=O": 4.32, "CH2": 1.67, "CH3": 0.0}
print("carbon   binding energy   shift   measured shift   (eV)")
for name in measured_shift:
    print(f"{name:6s} {binding[name]:14.2f} {binding[name] - binding['CH3']:9.2f} {measured_shift[name]:12.2f}")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(7, 2.8))
for name in measured_shift:
    shift = binding[name] - binding["CH3"]
    ax.plot([shift, shift], [0, 1], color=ORANGE, lw=3)
    ax.plot([measured_shift[name]] * 2, [0, -1], color="k", lw=3)
    ax.text(shift, 1.08, name, ha="center", color=ORANGE)
ax.axhline(0, color=GRAY, lw=1)
ax.text(12.3, 0.5, "computed", color=ORANGE, va="center")
ax.text(12.3, -0.5, "measured", color="k", va="center")
ax.set_xlim(12.5, -1)                                       # binding energy grows to the left
ax.set_ylim(-1.2, 1.5)
ax.set_yticks([])
ax.set_xlabel("C 1s binding energy relative to CH$_3$ (eV)")
ax.spines[["top", "right", "left"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The absolute values are 15 eV too large**: removing a $1s$ electron lets every other orbital contract, and Koopmans' theorem freezes them.
- **The shifts are right in order and about right in size**, because that error is nearly the same for every carbon and drops out of a difference.
- **The reason for the shift**: fluorine and oxygen pull electron density off their carbon. With less of the other electrons' cloud around it, a $1s$ electron feels more of the nuclear charge and is held more tightly.

## Your turn

1. **The basis.** In the first cell, run helium with `"sto-3g"`, `"6-31g"`, `"cc-pvdz"` and `"cc-pv5z"`. The energy only moves down. Why must it, and where does it stop?
2. **An ion that Hartree-Fock cannot hold.** Compute H$^-$ (`atom="H", charge=-1`) in the basis `"aug-cc-pvqz"`, with `scf.RHF` and then with `cc.CCSD`. The hydrogen atom has energy $-13.606$ eV. Which method says the second electron stays? The measured binding energy of that electron is 0.754 eV.
3. **Reading the sawtooth.** In Experiment 1, which atoms have the largest gap between the energy difference and the measurement? Explain the pattern with the number of electron pairs that ionization breaks.
4. **Carbon monoxide.** Repeat the nitrogen calculation for CO (`"C 0 0 0; O 0 0 1.128"`; without the symmetry labels, print the orbital energies). The measured bands are at 14.01, 16.91 and 19.72 eV. Does Koopmans' theorem get the order right this time?
5. **A better basis.** Rerun Experiment 4 with `"6-31g*"`, which adds $d$ functions to the heavy atoms. Do the shifts move toward the measured ones? Do the absolute binding energies?
