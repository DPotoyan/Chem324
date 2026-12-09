# Computed orbital data for Lecture 7.3

Both files are written by scripts in `scripts/` and read by the figures of `scripts/make_ch07_animations.py`
(and by the page cells synced from it). Nothing here is measured, except the bond lengths and bond energies copied
into `diatomics.json` for the readouts.

| file | written by | contents |
| :-- | :-- | :-- |
| `diatomics.json` | `scripts/make_ch07_mo_data.py` | valence orbitals of H2 to Ne2 and of LiH, HF, LiF, CO, NO, CN: energies, coefficients, the share of each atomic orbital |
| `ferrocene.json` | `scripts/make_ch07_ferrocene.py` | every valence level of ferrocene with its make-up, and three orbitals on a plane through the axis |
| `pi_orbitals.json` | `scripts/make_ch07_pi_data.py` | the pi orbitals of ethylene, butadiene, hexatriene and benzene by Hartree-Fock (PySCF, 6-31G): energies in eV, the matching level of Hückel's model, and for butadiene and benzene each orbital on a plane 0.5 angstrom above the molecule |

The method of the first two files is extended Hückel theory with Slater orbitals, as in `demos/16-demo-extended-huckel.md`. Two things
to know before reusing the numbers:

- **One constant is fitted.** In the diatomics the coupling between an s orbital of one atom and a p orbital of the
  other is multiplied by 0.85, so that the sigma(2p) and pi(2p) levels change places between N2 and O2, where
  photoelectron spectra put the switch. Without it the switch falls between O2 and F2.
- **No electron repulsion.** The model overstates how far a polar bond leans (LiF comes out wholly ionic), and it
  puts the empty pi(2p) level of Li2 below sigma*(2s), which is the wrong order.

The same diatomic data is pasted into `widgets/mo_diagram.mjs` between its two marker lines; rerun the script
instead of editing either copy.
