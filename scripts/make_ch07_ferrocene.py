"""Ferrocene by extended Hückel theory, for the ferrocene figure of Lecture 7.3.

The method is that of demos/16-demo-extended-huckel.md with iron added: one Slater orbital for each valence orbital
(H 1s; C 2s, 2p; Fe 4s, 4p and a 3d orbital that is a sum of two Slater functions), atomic levels H_ii, and
H_ij = 1.75 S_ij (H_ii + H_jj) / 2. The iron parameters are the ones in general use for extended Hückel work on
iron compounds (4s 1.90, -9.10 eV; 4p 1.90, -5.32 eV; 3d 5.35 and 2.00 with coefficients 0.5505 and 0.6260, -12.60 eV;
the two coefficients normalize the 3d function to 1.0001, which checks the set).

Overlaps are integrated numerically on an atom-centred grid from PySCF, so the Slater orbitals are used as they are.

Geometry: eclipsed rings (D5h), C-C 1.440, C-H 1.10, iron to ring plane 1.66 angstrom (Fe-C 2.063), hydrogens in the
plane of their ring.

Writes ch07/data/ferrocene.json: every level with its occupation and its make-up (iron d, iron s and p, ring pi, ring
sigma), and three orbitals on the plane through the five-fold axis and one carbon of each ring.

Run from the repo root:  .venv/bin/python scripts/make_ch07_ferrocene.py
"""
import json, os
from math import factorial
import numpy as np
from scipy.linalg import eigh

A0 = 0.529177
K_WH = 1.75
# (n, l, [(zeta, coefficient), ...], H_ii in eV)
SHELLS = {"H": [(1, 0, [(1.3, 1.0)], -13.6)],
          "C": [(2, 0, [(1.625, 1.0)], -21.4), (2, 1, [(1.625, 1.0)], -11.4)],
          "Fe": [(4, 0, [(1.90, 1.0)], -9.10), (4, 1, [(1.90, 1.0)], -5.32), (3, 2, [(5.35, 0.5505), (2.00, 0.6260)], -12.60)]}
VALENCE = {"H": 1, "C": 4, "Fe": 8}
# real angular functions, as functions of the unit vector (x, y, z)
ANGULAR = {0: [("s", lambda x, y, z: np.full_like(x, 0.28209479))],
           1: [("x", lambda x, y, z: 0.48860251 * x), ("y", lambda x, y, z: 0.48860251 * y), ("z", lambda x, y, z: 0.48860251 * z)],
           2: [("z2", lambda x, y, z: 0.31539157 * (3 * z * z - 1)), ("xz", lambda x, y, z: 1.09254843 * x * z),
               ("yz", lambda x, y, z: 1.09254843 * y * z), ("xy", lambda x, y, z: 1.09254843 * x * y),
               ("x2-y2", lambda x, y, z: 0.54627422 * (x * x - y * y))]}


def geometry():
    """Atoms of eclipsed ferrocene, in angstrom: iron at the origin, the five-fold axis along z."""
    rc = 1.440 / (2 * np.sin(np.pi / 5))
    atoms = [("Fe", (0.0, 0.0, 0.0))]
    for z in (1.66, -1.66):
        for k in range(5):
            a = 2 * np.pi * k / 5
            atoms.append(("C", (rc * np.cos(a), rc * np.sin(a), z)))
            atoms.append(("H", ((rc + 1.10) * np.cos(a), (rc + 1.10) * np.sin(a), z)))
    return atoms


def basis_of(atoms):
    """One entry per basis function: (atom index, symbol, shell letter, component, n, zetas, angular function, H_ii)."""
    out = []
    for i, (sym, _) in enumerate(atoms):
        for n, l, zetas, hii in SHELLS[sym]:
            for name, fn in ANGULAR[l]:
                out.append((i, sym, "spd"[l], name, n, zetas, fn, hii))
    return out


def values(atoms, basis, points):
    """Every basis function at every point (points in bohr): array of shape (points, functions)."""
    out = np.empty((len(points), len(basis)))
    for k, (i, _, _, _, n, zetas, fn, _) in enumerate(basis):
        d = points - np.array(atoms[i][1]) / A0
        r = np.maximum(np.linalg.norm(d, axis=1), 1e-12)
        rad = sum(c * (2 * z)**(n + 0.5) / np.sqrt(factorial(2 * n)) * r**(n - 1) * np.exp(-z * r) for z, c in zetas)
        out[:, k] = rad * fn(d[:, 0] / r, d[:, 1] / r, d[:, 2] / r)
    return out


def huckel(atoms):
    from pyscf import gto, dft
    mol = gto.M(atom=atoms, basis="sto-3g", verbose=0, spin=None if sum(VALENCE[s] for s, _ in atoms) % 2 == 0 else 1)
    grid = dft.gen_grid.Grids(mol)
    grid.level = 6
    grid.build()
    basis = basis_of(atoms)
    phi = values(atoms, basis, grid.coords)
    S = phi.T @ (phi * grid.weights[:, None])
    assert np.abs(np.diag(S) - 1).max() < 2e-3, np.abs(np.diag(S) - 1).max()
    S = (S + S.T) / 2
    np.fill_diagonal(S, 1.0)
    h = np.array([b[7] for b in basis])
    H = K_WH * S * (h[:, None] + h[None, :]) / 2
    np.fill_diagonal(H, h)
    E, C = eigh(H, S)
    return E, C, S, basis


def makeup(C, S, basis, atoms):
    """Mulliken share of each kind of basis function in each orbital."""
    G = C * (S @ C)
    kinds = []
    for i, sym, sh, name, *_ in basis:
        if sym == "Fe":
            kinds.append("d" if sh == "d" else "sp")
        elif sym == "C" and sh == "p" and name == "z":
            kinds.append("pi")                                       # the ring p orbital that points along the axis
        else:
            kinds.append("sigma")
    kinds = np.array(kinds)
    return {k: G[kinds == k].sum(0) for k in ("d", "sp", "pi", "sigma")}, G


def write_ferrocene():
    atoms = geometry()
    E, C, S, basis = huckel(atoms)
    share, G = makeup(C, S, basis, atoms)
    pairs = sum(VALENCE[s] for s, _ in atoms) // 2
    dnames = [b[3] for b in basis if b[2] == "d"]
    drows = [k for k, b in enumerate(basis) if b[2] == "d"]
    levels = []
    for i, e in enumerate(E):
        dpart = {n: float(G[r, i]) for n, r in zip(dnames, drows)}
        levels.append({"E": round(float(e), 3), "occ": 2 if i < pairs else 0,
                       **{k: round(float(np.clip(v[i], 0, 1)), 3) for k, v in share.items()},
                       "dmain": max(dpart, key=lambda name: dpart[name])})
    print(f"{len(E)} orbitals, {pairs} filled; HOMO {E[pairs - 1]:.2f}, LUMO {E[pairs]:.2f} eV")
    for i in range(pairs - 12, pairs + 6):
        L = levels[i]
        print(f"  {i - pairs + 1:+3d}  {L['E']:8.2f}  occ {L['occ']}  d {L['d']:.2f} ({L['dmain']:5s})  sp {L['sp']:.2f}  pi {L['pi']:.2f}  sigma {L['sigma']:.2f}")

    # the rings alone, for the levels of their pi orbitals
    rings = [a for a in atoms if a[0] != "Fe"]
    Er, Cr, Sr, br = huckel(rings)
    sr, _ = makeup(Cr, Sr, br, rings)
    ring_pi = [round(float(e), 3) for e, p in zip(Er, sr["pi"]) if p > 0.6]
    print("pi levels of the two rings alone:", ring_pi)

    # orbitals on the xz plane (bohr): the axis is vertical, one carbon of each ring lies in the plane
    xs, zs = np.linspace(-7.6, 7.6, 96), np.linspace(-6.4, 6.4, 82)
    X, Z = np.meshgrid(xs, zs)
    pts = np.column_stack([X.ravel(), np.zeros(X.size), Z.ravel()])
    phi = values(atoms, basis, pts)
    data = {"levels": levels, "pairs": pairs, "ring_pi": ring_pi, "iron": {"3d": -12.60, "4s": -9.10, "4p": -5.32},
            "atoms": [[s, [round(v, 4) for v in p]] for s, p in atoms], "x": [round(float(v), 3) for v in xs],
            "z": [round(float(v), 3) for v in zs], "maps": {}}
    return data, E, C, G, basis, phi, X.shape, pairs, levels


def pick_and_save():
    data, E, C, G, basis, phi, shape, pairs, levels = write_ferrocene()
    # three orbitals that show in the xz plane: the ring pi with d_xz (bonding), d_z2 (kept by the iron), their
    # antibonding partner
    def best(candidates, key):
        return max(candidates, key=key)
    occupied, empty = range(pairs), range(pairs, len(E))
    xz = [k for k, b in enumerate(basis) if b[2] == "d" and b[3] == "xz"][0]
    z2 = [k for k, b in enumerate(basis) if b[2] == "d" and b[3] == "z2"][0]
    picks = {"bonding": best([i for i in occupied if levels[i]["pi"] > 0.4], lambda i: G[xz, i]),
             "iron": best(occupied, lambda i: G[z2, i]),
             "antibonding": best(empty, lambda i: G[xz, i])}
    for name, i in picks.items():
        m = (phi @ C[:, i]).reshape(shape)
        k = np.unravel_index(np.argmax(np.abs(m)), m.shape)
        m = m * np.sign(m[k])
        data["maps"][name] = {"index": int(i), "E": levels[i]["E"], "values": [[round(float(v), 4) for v in row] for row in m]}
        print(f"map {name}: orbital {i - pairs + 1:+d}, E {levels[i]['E']:.2f} eV, d {levels[i]['d']:.2f}, pi {levels[i]['pi']:.2f}")
    os.makedirs("ch07/data", exist_ok=True)
    with open("ch07/data/ferrocene.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("wrote ch07/data/ferrocene.json", os.path.getsize("ch07/data/ferrocene.json") // 1024, "kB")


if __name__ == "__main__":
    pick_and_save()
