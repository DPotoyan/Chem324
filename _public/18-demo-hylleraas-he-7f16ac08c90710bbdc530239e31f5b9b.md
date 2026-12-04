---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Classic Recreated, Hylleraas and the Helium Atom

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-hylleraas-helium.ipynb)




```{code-cell} python
import numpy as np
import sympy as sp
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.linalg import eigh
from scipy.optimize import minimize_scalar
from pyscf import gto, scf, fci

plt.rcParams["figure.dpi"] = 150
EV = 27.2114                                      # one hartree in eV
EXACT = -2.903724377                              # helium, nucleus at rest, no relativity (hartree)
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
SIGNS = LinearSegmentedColormap.from_list("signs", [ORANGE, "white", TEAL])    # less, equal, more
```

:::{note} **What this lab does**

- Helium was the test that the old quantum theory failed. In 1929 Egil Hylleraas, working with a desk calculator, solved it to four figures by writing the distance between the two electrons, $r_{12}$, into the wavefunction [@hylleraas1929].
- [Lecture 6.1](../ch06/01-variational-method.md) reached $-77.49$ eV with one exponential and [Lecture 7.2](../ch07/02-hartree-fock.md) $-77.87$ eV with the best orbital. The exact energy is $-79.01$ eV. The missing 1.14 eV is the correlation energy, and this lab recovers it.
- sympy does the calculus that Hylleraas did by hand, numpy solves $\mathbf{H}\mathbf{c} = E\,\mathbf{S}\mathbf{c}$, and [PySCF](https://pyscf.org/) supplies the orbital-based answer to compare with.
- **Experiment 1**: one term, two terms, three terms. Hylleraas's 1929 result.
- **Experiment 2**: thirty-four terms against fifteen hundred products of orbitals.
- **Experiment 3**: what the wavefunction looks like when two electrons meet.
- **Experiment 4**: H$^-$, an ion that exists only because of correlation.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. Energies are in hartree ($E_h$ = 27.2114 eV) unless eV is written.

## Three coordinates instead of six

Two electrons have six coordinates. But the ground state of helium has no angular momentum, so its wavefunction cannot depend on how the atom is turned in space, only on the **triangle** formed by the nucleus and the two electrons: the sides $r_1$, $r_2$ and $r_{12}$. Hylleraas used the combinations

$$s = r_1 + r_2, \qquad t = r_1 - r_2, \qquad u = r_{12}$$

| coordinate | what it measures | where it has appeared |
|---|---|---|
| $s$ | the size of the atom | $e^{-\zeta(r_1 + r_2)} = e^{-\zeta s}$, the trial function of Lecture 6.1 |
| $t$ | one electron in, one out | exchanging the electrons turns $t$ into $-t$, so the singlet holds only even powers ([Lecture 7.1](../ch07/01-multi-electron-atoms.md)) |
| $u$ | the distance between the electrons | nowhere: no product of orbitals contains it |

The trial function is the old exponential times a polynomial,

$$\psi = e^{-\zeta s}\sum_i c_i\, s^{l_i}\, t^{2m_i}\, u^{n_i}$$

and the coefficients $c_i$ are found by the linear variational method of Lecture 6.1. Integrated over all orientations, the energy $E = (M - L)/N$ needs three integrals over the region $0 \le t \le u \le s$:

$$N = \int \psi^2\, u\,(s^2 - t^2)\, ds\, dt\, du$$

$$L = \int \psi^2\, (4Zsu - s^2 + t^2)\, ds\, dt\, du$$

$$\begin{aligned} M = \int \Big[\, & u\,(s^2 - t^2)\big(\psi_s^2 + \psi_t^2 + \psi_u^2\big) \\ & + 2\,\psi_u\big(s\,(u^2 - t^2)\,\psi_s + t\,(s^2 - u^2)\,\psi_t\big) \Big]\, ds\, dt\, du \end{aligned}$$

- $N$ is the normalization, $M$ the kinetic energy and $-L$ the potential energy: attraction to a nucleus of charge $Z$ and the repulsion $1/u$. Subscripts on $\psi$ are derivatives.
- With an exponential in front, every integrand is a polynomial times $e^{-s}$, and each term integrates to a ratio of factorials:

$$\int e^{-s}\, s^a\, u^b\, t^c\; ds\, dt\, du = \frac{(a + b + c + 2)!}{(c + 1)(b + c + 2)}$$

So the whole calculation is differentiation, multiplication of polynomials, and this one formula. That is work for sympy:

```{code-cell} python
s, t, u = sp.symbols("s t u", positive=True)

def integral(polynomial):
    """Integral of exp(-s) times a polynomial in s, t, u over 0 <= t <= u <= s, term by term."""
    total = 0
    for (a, c, b), coefficient in sp.Poly(polynomial, s, t, u).terms():
        total += coefficient * sp.factorial(a + b + c + 2) / ((c + 1) * (b + c + 2))
    return total

def matrices(terms, Z=2):
    """N, M and L between the functions exp(-s/2) g(s, t, u), one g for each entry of `terms`."""
    ds = [sp.diff(g, s) - g / 2 for g in terms]          # derivatives of exp(-s/2) g, exponential left out
    dt = [sp.diff(g, t) for g in terms]
    du = [sp.diff(g, u) for g in terms]
    mix = [s * (u**2 - t**2) * a + t * (s**2 - u**2) * b for a, b in zip(ds, dt)]
    n = len(terms)
    N, M, L = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1):
            product = terms[i] * terms[j]
            N[i, j] = N[j, i] = integral(u * (s**2 - t**2) * product)
            L[i, j] = L[j, i] = integral((4 * Z * s * u - s**2 + t**2) * product)
            M[i, j] = M[j, i] = integral(u * (s**2 - t**2) * (ds[i] * ds[j] + dt[i] * dt[j] + du[i] * du[j])
                                         + du[i] * mix[j] + du[j] * mix[i])
    return N, M, L
```

The exponent is handled by a change of scale, as in the lab [The Heitler-London Bond](17-demo-heitler-london.md). Shrink every length by a factor $k$: the kinetic energy grows as $k^2$ and the potential energy as $k$, so the three matrices are computed once and

$$\big(k^2\,\mathbf{M} - k\,\mathbf{L}\big)\,\mathbf{c} = E\,\mathbf{N}\,\mathbf{c}, \qquad \zeta = k/2$$

is solved for each trial $k$ until the lowest root stops falling.

```{code-cell} python
def solve(terms, Z=2, root=0):
    """Best energy (hartree), scale k and normalized coefficients for a list of terms."""
    terms = [sp.sympify(g) for g in terms]
    N, M, L = matrices(terms, Z)
    level = lambda k: eigh(k**2 * M - k * L, N, eigvals_only=True)[root]
    k = minimize_scalar(level, bounds=(0.2 * Z, 3 * Z), method="bounded", options={"xatol": 1e-9}).x
    E, C = eigh(k**2 * M - k * L, N)
    c = C[:, root] * np.sign(C[0, root]) * k**3 / (np.pi * np.sqrt(2))     # so that the integral of psi^2 is 1
    return E[root], k, c
```

## Experiment 1: one term, two, three

```{code-cell} python
E1, k1, c1 = solve([1])
print(f"one term:  E = {E1:.5f} hartree = {E1 * EV:.2f} eV,  zeta = {k1 / 2:.4f}  (27/16 = {27 / 16})")
```

One term, $\psi = e^{-\zeta s}$, is the screened product of Lecture 6.1, and the machinery returns its two numbers: $\zeta = 27/16$ and $-77.49$ eV. Now add terms one at a time.

```{code-cell} python
trials = {"1": [1],
          "1, s": [1, s],
          "1, t^2": [1, t**2],
          "1, u": [1, u],
          "1, u, t^2  (Hylleraas)": [1, u, t**2],
          "1, u, t^2, s, s^2, u^2": [1, u, t**2, s, s**2, u**2]}

print("terms                      E (hartree)   error (eV)   ionization (eV)")
for name, terms in trials.items():
    E, k, c = solve(terms)
    print(f"{name:25s}  {E:.5f}      {(E - EXACT) * EV:6.3f}       {(-2 - E) * EV:.3f}")
print(f"{'exact':25s}  {EXACT:.5f}                   {(-2 - EXACT) * EV:.3f}")
print(f"{'Hartree-Fock (Lecture 7.2)':25s} -2.86168      {(-2.86168 - EXACT) * EV:6.3f}")
```

- **A power of $s$ does nothing**: it only readjusts the size, which $\zeta$ had already set.
- **$t^2$ helps**: one electron close to the nucleus, the other farther out. This is radial correlation, and orbitals can describe it.
- **One power of $u$ does more than both**: the error falls from 1.53 to 0.34 eV. Its coefficient is positive, so the wavefunction is larger when the electrons are farther apart.
- **Three terms**: $-2.9024$ hartree, 0.035 eV from exact. Hartree-Fock, the best that any single product of orbitals can do, is 1.14 eV away.
- **The ionization energy**, measured from He$^+$ at $-2$ hartree: 24.56 eV with three terms and 24.58 eV with six. Measured: 24.587 eV. In 1929 this agreement was the proof that the new quantum mechanics worked for more than one electron. (The exact value for this Hamiltonian is 24.592 eV; the last 0.005 eV comes from the motion of the nucleus and from relativity.)

## Experiment 2: how fast it converges

Take every term $s^l\,t^{2m}\,u^n$ up to a total power $l + 2m + n$ and raise the limit. Errors are printed in millihartree (mEh; 1 mEh = 0.027 eV).

```{code-cell} python
def basis(order, odd=False):
    """Every term s^l t^(2m) u^n with l + 2m + n <= order. `odd` gives odd powers of t instead."""
    return [s**l * t**(2 * m + odd) * u**n
            for l in range(order + 1) for m in range(order + 1) for n in range(order + 1) if l + 2 * m + n <= order]

hylleraas = []
for order in range(6):
    E, k, c = solve(basis(order))
    hylleraas.append((len(basis(order)), E))
    print(f"up to power {order}: {len(basis(order)):3d} terms   E = {E:.7f}   error {1000 * (E - EXACT):8.4f} mEh")
```

The orbital route to the same number: a basis of orbitals, and every product of two of them (full configuration interaction, `FCI`, which for two electrons is exact in the basis).

```{code-cell} python
orbital = []
for name in ("cc-pvdz", "cc-pvtz", "cc-pvqz", "cc-pv5z"):
    atom = gto.M(atom="He", basis=name, verbose=0)
    E = fci.FCI(scf.RHF(atom).run()).kernel()[0]
    products = atom.nao * (atom.nao + 1) // 2      # symmetric products of two orbitals
    orbital.append((products, E))
    print(f"{name:8s} {atom.nao:3d} orbitals, {products:5d} products   E = {E:.7f}   error {1000 * (E - EXACT):8.4f} mEh")
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.8))
n, E = np.array(hylleraas).T
ax.loglog(n, 1000 * (E - EXACT), "o-", color=TEAL, lw=2, label="terms with $r_{12}$ (Hylleraas)")
n, E = np.array(orbital).T
ax.loglog(n, 1000 * (E - EXACT), "s-", color=ORANGE, lw=2, label="products of orbitals")
ax.axhline(1.6, color=GRAY, lw=1, ls="--")
ax.text(1500, 1.8, "1 kcal/mol", color=GRAY, ha="right", fontsize=9)
ax.set_xlabel("number of terms in the wavefunction")
ax.set_ylabel("error in the energy (millihartree)")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Seven terms with $r_{12}$ beat 1540 products of orbitals.** Thirty-four terms are within 0.004 millihartree, a ten-thousandth of an eV.
- **The orbital expansion crawls**: each larger basis (more $d$, $f$, $g$ functions) removes a little more than half of the remaining error. The dashed line, 1 kcal/mol, is the accuracy chemistry needs, and the orbital curve crosses it only after several hundred products.
- **Why**: Experiment 3.

## Experiment 3: when two electrons meet

`solve` returns normalized coefficients, so the wavefunction can be evaluated anywhere:

```{code-cell} python
def wavefunction(terms, k, c):
    """psi(r1, r2, r12) as a numpy function."""
    polynomial = sp.lambdify((s, t, u), sum(float(ci) * sp.sympify(g) for ci, g in zip(c, terms)), "numpy")
    return lambda r1, r2, r12: np.exp(-k * (r1 + r2) / 2) * polynomial(k * (r1 + r2), k * (r1 - r2), k * r12) + 0 * r12

product = wavefunction([1], *solve([1])[1:])
three = wavefunction([1, u, t**2], *solve([1, u, t**2])[1:])
many = wavefunction(basis(4), *solve(basis(4))[1:])
```

Hold electron 1 at 0.6 $a_0$ from the nucleus and ask where electron 2 is found. Left: the density of electron 2 from 22 terms minus that from the product function (teal more, orange less). Right: both electrons 0.6 $a_0$ from the nucleus, one carried around the other.

```{code-cell} python
:tags: [hide-input]

r_fixed = 0.6
side = np.linspace(-2.2, 2.2, 221)
Zg, Xg = np.meshgrid(side, side, indexing="ij")

def conditional(function):
    """Density of electron 2 on the grid, given electron 1 at r_fixed on the horizontal axis."""
    across, along = np.meshgrid(np.linspace(0, 7, 351), np.linspace(-7, 7, 701), indexing="ij")
    ring = 2 * np.pi * across * function(r_fixed, np.hypot(across, along), np.hypot(across, along - r_fixed))**2
    total = ring.sum() * 0.02 * 0.02               # all of electron 2, summed ring by ring
    return function(r_fixed, np.hypot(Xg, Zg), np.hypot(Xg, Zg - r_fixed))**2 / total

change = conditional(many) - conditional(product)

angle = np.linspace(-180, 180, 721)
apart = 2 * r_fixed * np.abs(np.sin(np.deg2rad(angle) / 2))

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw={"width_ratios": [0.8, 1]})
top = 0.5 * np.abs(change).max()
ax.contourf(Zg, Xg, np.clip(change, -top, top), levels=np.linspace(-top, top, 16), cmap=SIGNS)
ax.plot(0, 0, "o", color="k", ms=5)
ax.plot(r_fixed, 0, "o", color=CARDINAL, ms=5)
ax.text(0, -1.9, "nucleus black, electron 1 red", ha="center", fontsize=8)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
for function, name, color in ((product, "one term (a product)", GRAY), (three, "three terms", PURPLE), (many, "22 terms", TEAL)):
    ax2.plot(angle, function(r_fixed, r_fixed, apart) / function(r_fixed, r_fixed, 2 * r_fixed), color=color, lw=2, label=name)
ax2.set_xlabel("angle between the two electrons (degrees)")
ax2.set_ylabel(r"$\psi$ relative to opposite sides")
ax2.set_xticks([-180, -90, 0, 90, 180])
ax2.legend(frameon=False, fontsize=8, loc="lower right")
ax2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **The Coulomb hole.** Around electron 1 the density of electron 2 is lower than a product of orbitals says, and on the far side of the nucleus it is higher. The electrons avoid each other. [Lecture 7.2](../ch07/02-hartree-fock.md) drew this picture; here it comes from a wavefunction good to five figures.
- **A product cannot see the other electron**: the gray line is flat. Each electron feels only the average cloud of the other.
- **The cusp.** Where the electrons meet, the true wavefunction has a sharp V-shaped minimum. The repulsion $1/r_{12}$ becomes infinite there, and only a kink in $\psi$, an infinite curvature, can cancel it in the Schrödinger equation.
- **Why orbitals converge slowly**: a product of smooth orbitals is smooth in $r_{12}$. Building a kink out of smooth functions takes very many of them, as a Fourier series needs many sines for a corner. One term linear in $u$ has the kink built in.

The kink has a known slope: at $r_{12} = 0$ the exact wavefunction satisfies $\partial\psi/\partial r_{12} = \psi/2$. And the hole changes the averages:

```{code-cell} python
def mean(terms, k, c, quantity):
    """Average of a quantity written in the scaled coordinates s, t, u."""
    terms = [sp.sympify(g) for g in terms]
    table = np.array([[float(integral(u * (s**2 - t**2) * quantity * gi * gj)) for gj in terms] for gi in terms])
    return 2 * np.pi**2 / k**6 * c @ table @ c

print("terms   <r12>    <1/r12>   <r1>     slope of ln(psi) at the meeting point")
for terms in ([1], [1, u, t**2], basis(4)):
    E, k, c = solve(terms)
    psi, h = wavefunction(terms, k, c), 1e-5
    slope = (psi(1.0, 1.0, h) - psi(1.0, 1.0, 0.0)) / h / psi(1.0, 1.0, 0.0)
    print(f"{len(terms):3d}     {mean(terms, k, c, u / k):.4f}   {mean(terms, k, c, k / u):.4f}    {mean(terms, k, c, s / (2 * k)):.4f}   {slope:.3f}")
print("exact   1.4221   0.9458    0.9295   0.500")
```

- **The electrons are 10% farther apart** than the product function says (1.42 against 1.30 $a_0$), and repel each other less: $\langle 1/r_{12}\rangle$ falls from 1.05 to 0.95 hartree.
- **The atom itself hardly changes**: $\langle r_1\rangle$ grows by 4%, and that much is already in the Hartree-Fock orbital of Lecture 7.2 (0.927 $a_0$), a better shape than one exponential. Correlation rearranges the electrons relative to each other, not relative to the nucleus.
- **The slope approaches one-half** as terms are added. Nothing in the method demands it: the variational principle finds the cusp by lowering the energy.

## Experiment 4: an ion held together by correlation

The nuclear charge $Z$ is a parameter of `solve`. Give the nucleus one proton and two electrons: the hydride ion H$^-$.

```{code-cell} python
print("Z   ion    one term    three terms   22 terms    exact       one electron less")
for Z, name, exact in ((1, "H-", -0.527751), (2, "He", EXACT), (3, "Li+", -7.279913)):
    row = [solve(terms, Z)[0] for terms in ([1], [1, u, t**2], basis(4))]
    print(f"{Z}   {name:4s}  {row[0]:9.5f}   {row[1]:9.5f}    {row[2]:9.5f}   {exact:9.5f}   {-Z**2 / 2:8.5f}")
```

- **One term says H$^-$ does not exist**: $-0.4727$ hartree lies above a hydrogen atom and a free electron, $-0.5$ hartree. Hartree-Fock gives $-0.488$ and says the same.
- **Three terms bind it**: $-0.5253$ hartree. The second electron is held by 0.69 eV (exact: 0.75 eV), and all of that binding is correlation.
- **It matters**: in the outer layer of the Sun a small fraction of the hydrogen atoms carry a second electron, and this ion absorbs and emits most of the continuous visible light that reaches us.
- **Going up in $Z$** the one-term error stays near 0.055 hartree while the energy grows as $Z^2$: correlation matters least for highly charged ions and most for anions. The lab [Atoms with Hartree-Fock](11-demo-hartree-fock.md) found the same for H$^-$ with orbitals.

## What came of it

| | Hylleraas-type | orbital-based (Lectures 7.2 to 7.4) |
|---|---|---|
| wavefunction | contains $r_{12}$ | products of one-electron functions |
| error for helium | $3\times 10^{-6}$ hartree with 34 terms | $6\times 10^{-4}$ hartree with 1540 products |
| integrals | hard already for three electrons | the same four-index integrals for any molecule |
| used for | He, H$_2$ (James and Coolidge, 1933), Li, benchmarks | everything else |

- Chaim Pekeris carried the helium calculation to 1078 terms on an early electronic computer in 1959: $-2.903724$ hartree, good to nine figures [@pekeris1959].
- Modern "explicitly correlated" methods put one factor of $r_{12}$ into an orbital calculation to supply the cusp, and so gain the fast convergence of this lab for molecules of any size.

## Your turn

1. **The best fourth term.** Starting from Hylleraas's three terms `[1, u, t**2]`, try each fourth term among `s`, `s**2`, `u**2`, `s * u` and `t**2 * u`. Which lowers the energy most? Can you say why before running it?
2. **The triplet.** The lowest triplet of helium, $1s2s\ {}^3S$, has an antisymmetric space part: only odd powers of $t$. Run `solve(basis(2, odd=True))` and express the energy in eV above the ground state. Lecture 7.1 quotes 19.82 eV. Why is one exponent $\zeta$ a poorer starting point for this state than for the ground state?
3. **How small can the nucleus be?** With `basis(4)`, lower $Z$ below 1 in steps of 0.01 until the energy rises above $-Z^2/2$, the energy with one electron gone. Below this critical charge (0.911 exactly) a nucleus cannot hold two electrons.
4. **Screening, measured.** For `basis(4)` and $Z$ = 1, 2, 3 print the best $\zeta = k/2$ and compare with $Z - 5/16$ from Lecture 6.1. Does a long expansion still want the screened exponent?
5. **The virial theorem.** For any of the fitted functions the kinetic energy is $k^2\,\mathbf{c}^T\mathbf{M}\mathbf{c}$ and the potential energy $-k\,\mathbf{c}^T\mathbf{L}\mathbf{c}$, with $\mathbf{c}$ normalized so that $\mathbf{c}^T\mathbf{N}\mathbf{c} = 1$ (use the eigenvector straight from `eigh`). Check that $2\langle T\rangle = -\langle V\rangle$ at the best $k$ and not at any other. Why does optimizing the scale guarantee it?
