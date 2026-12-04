"""Orbital data for the molecular orbital diagrams of Lectures 7.3 and 7.4.

Diatomic molecules: extended Hückel theory (the method of demos/16-demo-extended-huckel.md) for the valence
orbitals of H2 to Ne2 and of LiH, HF, LiF, CO, NO, CN, each at its measured bond length.

  * basis: one Slater orbital r^(n-1) exp(-zeta r) for each valence s and p orbital (exponents and atomic levels H_ii
    in PAR below; H, C, N, O are those of the lab);
  * overlaps: exact, by Gauss quadrature in the elliptical coordinates of the two nuclei;
  * H_ij = K S_ij (H_ii + H_jj) / 2 with K = 1.75, EXCEPT between an s orbital of one atom and a p orbital of the
    other, where K is multiplied by F_SP = 0.85.

That one extra constant is fitted. With F_SP = 1 the sigma(2p) level lies above pi(2p) from B2 through O2 and the
order switches only at F2; photoelectron spectra put the switch between N2 and O2. F_SP = 0.85 moves it there and
leaves every heteronuclear order as it was (the HOMO of CO stays the sigma lone pair).

Writes ch07/data/diatomics.json (read by the figures of scripts/make_ch07_animations.py) and pastes the same data
into widgets/mo_diagram.mjs between its two marker lines.

Ferrocene, for the last figure of Lecture 7.4, has its own script: scripts/make_ch07_ferrocene.py.

Run from the repo root:  .venv/bin/python scripts/make_ch07_mo_data.py
"""
import json, os, re
from math import factorial
import numpy as np
from scipy.linalg import eigh

A0 = 0.529177
K_WH, F_SP = 1.75, 0.85

# valence shells: (n, Slater exponent, H_ii in eV)
PAR = {"H": {"s": (1, 1.3, -13.6)}, "He": {"s": (1, 1.6875, -24.6)},
       "Li": {"s": (2, 0.65, -5.4), "p": (2, 0.65, -3.5)}, "Be": {"s": (2, 0.975, -10.0), "p": (2, 0.975, -6.0)},
       "B": {"s": (2, 1.3, -15.2), "p": (2, 1.3, -8.5)}, "C": {"s": (2, 1.625, -21.4), "p": (2, 1.625, -11.4)},
       "N": {"s": (2, 1.95, -26.0), "p": (2, 1.95, -13.4)}, "O": {"s": (2, 2.275, -32.3), "p": (2, 2.275, -14.8)},
       "F": {"s": (2, 2.425, -40.0), "p": (2, 2.425, -17.4)}, "Ne": {"s": (2, 2.879, -43.2), "p": (2, 2.879, -20.0)}}
VAL = {"H": 1, "He": 2, "Li": 1, "Be": 2, "B": 3, "C": 4, "N": 5, "O": 6, "F": 7, "Ne": 8}

# key, atoms, distance (angstrom), note on the distance, measured {charge: (bond length pm, bond energy eV)}
MOLECULES = [
    ("H2", "H", "H", 0.741, "", {0: (74, 4.75), 1: (106, 2.79)}),
    ("He2", "He", "He", 1.08, "drawn at the bond length of He2+", {0: (None, 0), 1: (108, 2.47)}),
    ("Li2", "Li", "Li", 2.673, "", {0: (267, 1.1)}),
    ("Be2", "Be", "Be", 2.45, "", {0: (245, 0.1)}),
    ("B2", "B", "B", 1.590, "", {0: (159, 3.0)}),
    ("C2", "C", "C", 1.243, "", {0: (124, 6.2)}),
    ("N2", "N", "N", 1.098, "", {0: (110, 9.8), 1: (112, 8.7)}),
    ("O2", "O", "O", 1.208, "", {0: (121, 5.1), 1: (112, None), -1: (135, None), -2: (149, None)}),
    ("F2", "F", "F", 1.412, "", {0: (141, 1.6)}),
    ("Ne2", "Ne", "Ne", 1.75, "drawn at 175 pm", {0: (None, 0)}),
    ("LiH", "Li", "H", 1.595, "", {0: (160, 2.5)}),
    ("HF", "H", "F", 0.917, "", {0: (92, 5.9)}),
    ("LiF", "Li", "F", 1.564, "", {0: (156, 5.9)}),
    ("CO", "C", "O", 1.128, "", {0: (113, 11.1)}),
    ("NO", "N", "O", 1.151, "", {0: (115, 6.5), 1: (106, None)}),
    ("CN", "C", "N", 1.172, "", {0: (117, 7.7)}),
]
# labels and kinds (b bonding, a antibonding, n nonbonding) of the heteronuclear orbitals, in order of energy
# within the sigma block and within the pi block
HETERO = {
    "LiH": {"s": [("σ", "b"), ("Li 2s", "n"), ("σ*", "a")], "p": [("Li 2p", "n")]},
    "HF": {"s": [("F 2s", "n"), ("σ", "b"), ("σ*", "a")], "p": [("F 2p", "n")]},
    "LiF": {"s": [("F 2s", "n"), ("σ", "b"), ("Li 2s", "n"), ("σ*", "a")], "p": [("F 2p", "n"), ("Li 2p", "n")]},
}
# The lowest charge offered. Li2 takes no extra electron: the model puts its empty pi(2p) level below sigma*(2s),
# the wrong order, so it would predict a stronger bond for Li2- when the measured one is weaker.
MIN_CHARGE = {"Li2": 0}
LIKE_N2 = {"s": [("σ_{2s}", "b"), ("σ*_{2s}", "a"), ("σ_{2p}", "b"), ("σ*_{2p}", "a")], "p": [("π_{2p}", "b"), ("π*_{2p}", "a")]}
ONLY_S = {"s": [("σ_{1s}", "b"), ("σ*_{1s}", "a")], "p": []}

_x, _w = np.polynomial.laguerre.laggauss(90)
_y, _v = np.polynomial.legendre.leggauss(90)


def radial(n, zeta, r):
    """Normalized radial part of a Slater orbital."""
    return (2 * zeta)**(n + 0.5) / np.sqrt(factorial(2 * n)) * r**(n - 1) * np.exp(-zeta * r)


def diatomic(A, B, R_ang):
    """Extended Hückel levels of the diatomic A-B: A at z = 0, B at z = R, p_z of both pointing along +z."""
    R = R_ang / A0
    rate = (min(p[1] for p in PAR[A].values()) + min(p[1] for p in PAR[B].values())) * R / 2
    XI, ETA = 1 + _x[:, None] / rate, _y[None, :]
    W = (_w * np.exp(_x))[:, None] / rate * _v[None, :] * (R / 2)**3 * (XI**2 - ETA**2)
    rA, rB = R * (XI + ETA) / 2, R * (XI - ETA) / 2
    zA, zB = R * (1 + XI * ETA) / 2, R * (XI * ETA - 1) / 2
    rho2 = (R / 2)**2 * (XI**2 - 1) * (1 - ETA**2)
    ang = {"s": lambda r, z: 1 / np.sqrt(4 * np.pi) + 0 * r, "p": lambda r, z: np.sqrt(3 / (4 * np.pi)) * z / r}
    sig = [(A, sh, rA, zA, 0) for sh in PAR[A]] + [(B, sh, rB, zB, 1) for sh in PAR[B]]
    f = [radial(*PAR[a][sh][:2], r) * ang[sh](r, z) for a, sh, r, z, _ in sig]
    n = len(sig)
    S = np.eye(n)
    for i in range(n):
        for j in range(n):
            if sig[i][4] != sig[j][4]:
                S[i, j] = 2 * np.pi * np.sum(W * f[i] * f[j])
    h = np.array([PAR[a][sh][2] for a, sh, *_ in sig])
    Kij = np.array([[K_WH * (F_SP if si[1] != sj[1] else 1.0) for sj in sig] for si in sig])
    H = Kij * S * (h[:, None] + h[None, :]) / 2
    np.fill_diagonal(H, h)
    Es, Cs = eigh(H, S)
    blocks = {"s": (Es, Cs, S, [(a_, sh, at) for a_, sh, _, _, at in sig])}
    pis = [(X, at) for X, at in ((A, 0), (B, 1)) if "p" in PAR[X]]
    if len(pis) == 2:
        px = [radial(*PAR[X]["p"][:2], r) * np.sqrt(3 / (4 * np.pi)) / r for X, r in ((A, rA), (B, rB))]
        sp = np.pi * np.sum(W * rho2 * px[0] * px[1])
        P = np.array([[1, sp], [sp, 1]])
        hp = np.array([PAR[A]["p"][2], PAR[B]["p"][2]])
        Hp = K_WH * P * (hp[:, None] + hp[None, :]) / 2
        np.fill_diagonal(Hp, hp)
        Ep, Cp = eigh(Hp, P)
        blocks["p"] = (Ep, Cp, P, [(A, "p", 0), (B, "p", 1)])
    elif len(pis) == 1:
        X, at = pis[0]
        blocks["p"] = (np.array([PAR[X]["p"][2]]), np.eye(1), np.eye(1), [(X, "p", at)])
    return blocks


def diatomics():
    out = []
    for key, A, B, R, note, measured in MOLECULES:
        blocks = diatomic(A, B, R)
        names = HETERO.get(key) or (ONLY_S if "p" not in PAR[A] else LIKE_N2)
        mos = []
        for typ, (E, C, S, basis) in blocks.items():
            for i, e in enumerate(E):
                c = C[:, i]
                if c[np.argmax(np.abs(c))] < 0:
                    c = -c
                gross = c * (S @ c)                                  # Mulliken gross population of each basis function
                label, kind = names[typ][i]
                mos.append({"E": round(float(e), 2), "type": typ, "label": label, "kind": kind,
                            "c": [round(float(v), 4) for v in c],
                            "gross": [round(float(v), 3) for v in gross],
                            "shareB": round(float(np.clip(sum(g for g, b in zip(gross, basis) if b[2] == 1), 0, 1)), 3)})
        mos.sort(key=lambda m: (m["E"], m["type"]))
        out.append({
            "key": key, "A": A, "B": B, "R": R, "note": note, "electrons": VAL[A] + VAL[B],
            "minCharge": MIN_CHARGE.get(key, -2),
            "basis": {typ: [[b[2], b[1]] for b in blocks[typ][3]] for typ in blocks},
            "atoms": [{"symbol": X, "shells": {sh: {"n": p[0], "zeta": p[1], "E": p[2]} for sh, p in PAR[X].items()}}
                      for X in (A, B)],
            "mos": mos,
            "measured": {str(q): list(v) for q, v in measured.items()},
        })
    return out


def check(data):
    """The orders the constant F_SP was chosen for, and a table to read."""
    by = {m["key"]: m for m in data}
    order = lambda key: [m["label"] for m in by[key]["mos"]]
    for key in ("B2", "C2", "N2", "CO", "CN"):
        assert order(key).index("π_{2p}") < order(key).index("σ_{2p}"), key
    for key in ("O2", "F2"):
        assert order(key).index("σ_{2p}") < order(key).index("π_{2p}"), key
    for m in data:
        left, line = m["electrons"], []
        for mo in m["mos"]:
            cap = 4 if mo["type"] == "p" else 2
            n = min(left, cap); left -= n
            line.append(f"{mo['label']} {mo['E']:.2f} [{n}] B:{mo['shareB']:.2f}")
        print(f"{m['key']:4s}", " | ".join(line))


def write_diatomics():
    data = diatomics()
    check(data)
    os.makedirs("ch07/data", exist_ok=True)
    with open("ch07/data/diatomics.json", "w") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    print("wrote ch07/data/diatomics.json")
    path = "widgets/mo_diagram.mjs"
    if os.path.exists(path):
        text = open(path).read()
        block = "// DATA-BEGIN (written by scripts/make_ch07_mo_data.py; do not edit by hand)\nconst DATA = " + \
            json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n// DATA-END"
        new, count = re.subn(r"// DATA-BEGIN.*?// DATA-END", lambda _: block, text, flags=re.S)
        assert count == 1, "marker lines not found in " + path
        open(path, "w").write(new)
        print("updated", path)


if __name__ == "__main__":
    write_diatomics()
