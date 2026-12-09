"""Pi orbitals of conjugated molecules by Hartree-Fock, for the figures of Lecture 7.3.

Ethylene, butadiene, hexatriene and benzene, flat in the xy plane, RHF in the 6-31G basis (PySCF). A flat
molecule's pi orbitals change sign under z -> -z, so they are the orbitals built from p_z functions alone. For each
molecule the script keeps every filled pi orbital and as many empty ones (the lowest), their energies in eV, and
next to each the level of Huckel's model, x in E = alpha + x beta, matched in order of energy. For butadiene and
benzene it also stores each orbital on a plane 0.5 angstrom above the molecule.

Writes ch07/data/pi_orbitals.json. Run from the repo root:
    .venv/bin/python scripts/make_ch07_pi_data.py
"""
import json
import numpy as np
from pyscf import gto, scf

EV, A0 = 27.2114, 0.529177


def polyene(n):
    """Atoms of an all-trans polyene with n double bonds, flat in the xy plane (angstrom); as in demo 13."""
    bonds = [1.34 if k % 2 == 0 else 1.46 for k in range(2 * n - 1)]
    tilt = np.deg2rad((180 - 124) / 2)
    C = [np.zeros(2)]
    for k, length in enumerate(bonds):
        C.append(C[-1] + length * np.array([np.cos(tilt), np.sin(tilt) * (-1)**k]))
    C = np.array(C)
    C -= C.mean(axis=0)
    atoms = [("C", (x, y, 0.0)) for x, y in C]
    turn = lambda v, deg: np.array([[np.cos(np.deg2rad(deg)), -np.sin(np.deg2rad(deg))],
                                    [np.sin(np.deg2rad(deg)), np.cos(np.deg2rad(deg))]]) @ v
    for i in range(len(C)):
        to = [(C[j] - C[i]) / np.linalg.norm(C[j] - C[i]) for j in (i - 1, i + 1) if 0 <= j < len(C)]
        if len(to) == 2:
            away = -(to[0] + to[1])
            directions = [away / np.linalg.norm(away)]
        else:
            directions = [turn(to[0], 120), turn(to[0], -120)]
        atoms += [("H", (*(C[i] + 1.09 * d), 0.0)) for d in directions]
    return atoms, [(i, i + 1) for i in range(len(C) - 1)]


def benzene():
    ang = np.pi / 2 - np.arange(6) * np.pi / 3
    atoms = [("C", (1.397 * np.cos(a), 1.397 * np.sin(a), 0.0)) for a in ang]
    atoms += [("H", (2.481 * np.cos(a), 2.481 * np.sin(a), 0.0)) for a in ang]
    return atoms, [(i, (i + 1) % 6) for i in range(6)]


def huckel(bonds, n):
    A = np.zeros((n, n))
    for i, j in bonds:
        A[i, j] = A[j, i] = 1
    return np.linalg.eigvalsh(A)[::-1]                    # x, largest first: the lowest level first (beta < 0)


def solve(atoms, bonds, maps=None):
    mol = gto.M(atom=atoms, basis="6-31g", verbose=0)
    mf = scf.RHF(mol).run()
    pz = np.array(["pz" in label for label in mol.ao_labels()])
    is_pi = np.abs(mf.mo_coeff[~pz]).max(axis=0) < 1e-6   # nothing but p_z functions
    nocc = mol.nelectron // 2
    nC = sum(1 for a in atoms if a[0] == "C")
    filled = [k for k in range(nocc) if is_pi[k]]
    empty = [k for k in range(nocc, mol.nao) if is_pi[k]][:nC - len(filled)]
    assert len(filled) == nC // 2
    x = huckel(bonds, nC)
    out = {"carbons": [[round(c / 1.0, 4) for c in a[1][:2]] for a in atoms if a[0] == "C"],
           "bonds": [list(b) for b in bonds],
           "levels": [{"E": round(float(mf.mo_energy[k]) * EV, 3), "x": round(float(x[i]), 4), "filled": k < nocc}
                      for i, k in enumerate(filled + empty)]}
    if maps:
        (x0, x1, nx), (y0, y1, ny) = maps
        gx, gy = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)
        X, Y = np.meshgrid(gx, gy)
        pts = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, 0.5)]) / A0
        above = np.array([[*a[1][:2], 0.5] for a in atoms if a[0] == "C"]) / A0      # a point over each carbon
        ks = filled + empty
        Cpi = mf.mo_coeff[:, ks].copy()
        at = mol.eval_gto("GTOval", above)
        for i in range(len(ks) - 1):                      # a degenerate pair: turn it so that one orbital has a node at carbon 0
            if abs(mf.mo_energy[ks[i + 1]] - mf.mo_energy[ks[i]]) < 1e-5:
                a0, b0 = at[0] @ Cpi[:, i], at[0] @ Cpi[:, i + 1]
                t = np.arctan2(a0, b0)
                Cpi[:, i], Cpi[:, i + 1] = (np.sin(t) * Cpi[:, i] + np.cos(t) * Cpi[:, i + 1],
                                            np.cos(t) * Cpi[:, i] - np.sin(t) * Cpi[:, i + 1])
        for i in range(len(ks)):                          # sign: positive over the first carbon where the orbital is not zero
            v = at @ Cpi[:, i]
            Cpi[:, i] *= np.sign(v[np.argmax(np.abs(v) > 0.2 * np.abs(v).max())])
        ao = mol.eval_gto("GTOval", pts)
        out["gx"], out["gy"] = [round(float(v), 3) for v in gx], [round(float(v), 3) for v in gy]
        for i, lev in enumerate(out["levels"]):
            v = (ao @ Cpi[:, i]).reshape(ny, nx)
            lev["map"] = [[round(float(u), 3) for u in row] for row in v]
            lev["carbons"] = [round(float(u), 3) for u in at @ Cpi[:, i]]
    return out


if __name__ == "__main__":
    data = {}
    for name, n in (("ethylene", 1), ("butadiene", 2), ("hexatriene", 3)):
        atoms, bonds = polyene(n)
        data[name] = solve(atoms, bonds, maps=((-3.6, 3.6, 73), (-2.2, 2.2, 45)) if n == 2 else None)
    atoms, bonds = benzene()
    data["benzene"] = solve(atoms, bonds, maps=((-3.0, 3.0, 61), (-3.0, 3.0, 61)))
    json.dump(data, open("ch07/data/pi_orbitals.json", "w"), separators=(",", ":"))
    for name, d in data.items():
        print(name, [(l["E"], l["x"], l["filled"]) for l in d["levels"]])
    E = np.array([l["E"] for d in data.values() for l in d["levels"] if l["filled"]])
    x = np.array([l["x"] for d in data.values() for l in d["levels"] if l["filled"]])
    slope, intercept = np.polyfit(x, E, 1)
    print(f"filled levels: E = {intercept:.2f} + {slope:.2f} x eV, rms {np.sqrt(np.mean((E - intercept - slope * x)**2)):.2f} eV")
    E = np.array([l["E"] for d in data.values() for l in d["levels"] if not l["filled"]])
    x = np.array([l["x"] for d in data.values() for l in d["levels"] if not l["filled"]])
    slope, intercept = np.polyfit(x, E, 1)
    print(f"empty levels:  E = {intercept:.2f} + {slope:.2f} x eV, rms {np.sqrt(np.mean((E - intercept - slope * x)**2)):.2f} eV")
