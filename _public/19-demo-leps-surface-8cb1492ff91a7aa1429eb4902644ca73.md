---
kernelspec:
  name: python3
  display_name: Python 3
---

# DEMO: A Classic Recreated, the First Potential Energy Surface

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-demo-leps-surface.ipynb)




```{code-cell} python
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize_scalar, brentq
from pyscf import gto, scf, fci

plt.rcParams["figure.dpi"] = 150
EV, A0, KCAL = 27.2114, 0.529177, 627.5095        # hartree in eV, bohr in angstrom, hartree in kcal/mol
AMU, CM = 1822.888, 219474.63                     # atomic mass unit in electron masses, hartree in cm^-1
TEAL, CARDINAL, GRAY, PURPLE, ORANGE = "#107895", "#C8102E", "#6c757d", "#6a3d9a", "#e07b00"
```

:::{note} **What this lab does**

- In 1931 Henry Eyring and Michael Polanyi drew the first potential energy surface of a chemical reaction, H + H$_2$ [@eyring1931]. They had no way to solve the Schrödinger equation for three atoms. They used a formula of Fritz London, the Heitler-London picture of the bond, and the measured spectrum of H$_2$.
- The lab [The Reaction H + H$_2$](15-demo-h-plus-h2.md) computed that surface from first principles: 171 calculations. Here the whole surface is **one formula**, and it comes close.
- **Experiment 1**: London's formula and Eyring and Polanyi's surface, with its famous flaw.
- **Experiment 2**: Sato's repair (1955), checked against full configuration interaction.
- **Experiment 3**: a reaction that releases energy, F + H$_2$. Where the energy goes.
- **Experiment 4**: the same reaction backwards. Which kind of energy makes it go: Polanyi's rules.
- **Your turn**: five short tasks at the end.

:::

PySCF does not run in the browser. Open the notebook in Colab with the badge above; its first cell installs the program. Lengths are in $a_0$ and energies in eV, as in the H + H$_2$ lab.

## London's formula

The lab [The Heitler-London Bond](17-demo-heitler-london.md) found two curves for a pair of hydrogen atoms, each made of a Coulomb part $Q$ and an exchange part $X$:

$$E_\text{bound} = \frac{Q + X}{1 + S^2}, \qquad E_\text{unbound} = \frac{Q - X}{1 - S^2}$$

For three atoms A, B, C, each with one electron, London wrote down the lowest energy in the same approximation, leaving out the overlap $S$:

$$\begin{aligned} E = {} & Q_{AB} + Q_{BC} + Q_{AC} \\ & - \sqrt{\tfrac{1}{2}\big[(X_{AB} - X_{BC})^2 + (X_{BC} - X_{AC})^2 + (X_{AC} - X_{AB})^2\big]} \end{aligned}$$

- **Each pair brings its own $Q$ and $X$**, functions of that pair's distance only.
- **Check**: move C far away. Then $X_{BC} = X_{AC} = 0$, the root is $|X_{AB}|$, and $E = Q_{AB} + X_{AB}$: the bound curve of the molecule AB.
- **Not a sum of bonds**: with all three atoms close, the exchange parts partly cancel under the root. An electron pair cannot bond in two directions at once.

```{code-cell} python
def london(Q, X):
    """London's formula. Q and X hold the Coulomb and exchange parts of the pairs AB, BC, AC."""
    X_ab, X_bc, X_ac = X
    return sum(Q) - np.sqrt(((X_ab - X_bc)**2 + (X_bc - X_ac)**2 + (X_ac - X_ab)**2) / 2)
```

## Experiment 1: Eyring and Polanyi, 1931

Where do $Q$ and $X$ come from? Not from theory: in 1931 the Heitler-London integrals gave only two-thirds of the bond energy. Eyring and Polanyi took the bound curve from **experiment**, as the Morse curve fitted to the spectrum of H$_2$ ([Lecture 4.3](../ch04/03-molecular-vibrations.md)),

$$E_\text{bound}(r) = D_e\Big[e^{-2\beta(r - r_e)} - 2\,e^{-\beta(r - r_e)}\Big] = Q + X$$

and split it with one number from theory: the Coulomb part is about **14%** of the total at every distance. (The Heitler-London lab found 0.46 eV out of 3.16 eV at the minimum: 14%.)

```{code-cell} python
def morse(D_e, r_e, beta):
    """A Morse curve from its constants in eV, angstrom and 1/angstrom, kept in atomic units."""
    return dict(D=D_e / EV, r_e=r_e / A0, beta=beta * A0)

H2 = morse(4.747, 0.7414, 1.942)

def bound(r, D, r_e, beta):
    x = np.exp(-beta * (r - r_e))
    return D * (x**2 - 2 * x)

def eyring_polanyi(r_ab, r_bc, r_ac, coulomb=0.14):
    """Three H atoms: every pair's Morse energy split into a Coulomb share and an exchange share."""
    pairs = [bound(r, **H2) for r in (r_ab, r_bc, r_ac)]
    return london([coulomb * e for e in pairs], [(1 - coulomb) * e for e in pairs])

E_reactants = -H2["D"]                             # H + H2, the molecule at the bottom of its well
```

Put the atoms on a line, A, B, C, with $r_1$ from A to B and $r_2$ from B to C. Two helper functions find the valley floor and the highest point along it:

```{code-cell} python
def on_a_line(surface, **options):
    """Turn a function of three distances into V(r1, r2) for atoms on a line."""
    return lambda r1, r2: surface(r1, r2, r1 + r2, **options)

def valley_floor(V, difference):
    """For each value of r1 - r2, the r1 and r2 of lowest energy."""
    total = np.linspace(2.0, 5.0, 601)[:, None] + np.abs(difference)[None, :]
    r1, r2 = (total + difference) / 2, (total - difference) / 2
    best, column = np.argmin(V(r1, r2), axis=0), np.arange(len(difference))
    return r1[best, column], r2[best, column]

difference = np.linspace(-3.5, 3.5, 281)
V_ep = on_a_line(eyring_polanyi)
floor_ep = valley_floor(V_ep, difference)
profile_ep = (V_ep(*floor_ep) - E_reactants) * EV

middle = len(difference) // 2
print(f"highest point of the path: {profile_ep.max():.3f} eV = {profile_ep.max() * KCAL / EV:.1f} kcal/mol, at r1 - r2 = {abs(difference[np.argmax(profile_ep)]):.2f} a0")
print(f"symmetric point r1 = r2 = {floor_ep[0][middle]:.2f} a0: {profile_ep[middle]:.3f} eV = {profile_ep[middle] * KCAL / EV:.1f} kcal/mol")
```

```{code-cell} python
:tags: [hide-input]

def draw_map(ax, V, zero, floor=None, top=3.0, step=0.25, limits=(0.9, 5.5)):
    """Contour map of V(r1, r2) in eV above `zero`."""
    fine = np.linspace(*limits, 220)
    R1, R2 = np.meshgrid(fine, fine, indexing="ij")
    Z = (V(R1, R2) - zero) * EV
    ax.contourf(R1, R2, Z, levels=np.arange(0, top + 0.01, step), cmap="Greys", extend="max", alpha=0.6)
    ax.contour(R1, R2, Z, levels=np.arange(0, top + 0.01, step), colors="k", linewidths=0.4)
    if floor is not None:
        ax.plot(*floor, color=PURPLE, lw=2)
    ax.set_xlabel("$r_1$, A to B ($a_0$)")
    ax.set_ylabel("$r_2$, B to C ($a_0$)")
    ax.set_aspect("equal")

fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.5), gridspec_kw={"width_ratios": [1, 0.9]})
draw_map(ax, V_ep, E_reactants, floor_ep)
ax.text(4.4, 1.95, "A + BC", color=PURPLE, ha="center")
ax.text(1.95, 4.4, "AB + C", color=PURPLE, rotation=90, va="center")
ax2.plot(difference, profile_ep, color=PURPLE, lw=2)
ax2.set_xlabel("$r_1 - r_2$ ($a_0$)")
ax2.set_ylabel("energy along the valley floor (eV)")
ax2.set_xlim(-3, 3)
ax2.set_ylim(-0.05, 0.75)
ax2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **Two valleys and a pass**, from one formula and the constants of H$_2$. The barrier, 14 kcal/mol, is a small fraction of the 109 kcal/mol needed to break the bond first: the new bond forms as the old one breaks. This was the first explanation of why reactions have activation energies much smaller than bond energies.
- **The right size**: the best modern value is 9.6 kcal/mol [@diedrich1992].
- **The flaw**: the top of the pass is not a single saddle. There are two passes with a shallow basin between them, 2.5 kcal/mol deep, where a symmetric H$_3$ molecule could sit. It was nicknamed "Lake Eyring". No such molecule exists.

## Experiment 2: Sato's repair

In 1955 Shin Sato removed the guess that $Q$ is a fixed share of the Morse curve [@sato1955]. The pair has **two** curves, bound and unbound, and two unknowns $Q$ and $X$, so use both. For the unbound curve, which no spectrum shows directly, he proposed a Morse curve with its attractive term turned around,

$$E_\text{unbound}(r) = \frac{D_e}{2}\Big[e^{-2\beta(r - r_e)} + 2\,e^{-\beta(r - r_e)}\Big]$$

and he kept the overlap of the Heitler-London formulas as one adjustable constant, $S^2 = k$. Solving the two equations at the top for $Q$ and $X$:

$$Q = \tfrac{1}{2}\big[(1 + k)\,E_\text{bound} + (1 - k)\,E_\text{unbound}\big]$$

$$X = \tfrac{1}{2}\big[(1 + k)\,E_\text{bound} - (1 - k)\,E_\text{unbound}\big]$$

and London's energy is divided by $1 + k$. The name LEPS collects the authors: London, Eyring, Polanyi, Sato.

```{code-cell} python
def unbound(r, D, r_e, beta):
    x = np.exp(-beta * (r - r_e))
    return D * (x**2 + 2 * x) / 2

def parts(r, curve, k):
    """Coulomb and exchange parts of one pair, each already divided by 1 + k."""
    weight = (1 - k) / (1 + k)
    return (bound(r, **curve) + weight * unbound(r, **curve)) / 2, (bound(r, **curve) - weight * unbound(r, **curve)) / 2

def leps(r_ab, r_bc, r_ac, AB=H2, BC=H2, AC=H2, k=(0.13, 0.13, 0.13)):
    """London-Eyring-Polanyi-Sato energy of three atoms (hartree; three separate atoms are zero)."""
    Q, X = zip(parts(r_ab, AB, k[0]), parts(r_bc, BC, k[1]), parts(r_ac, AC, k[2]))
    return london(Q, X)
```

How good is the turned-around Morse curve? The triplet state of H$_2$ can be computed today (full configuration interaction, as in the Heitler-London lab):

```{code-cell} python
E_atom = scf.UHF(gto.M(atom="H", basis="cc-pvtz", spin=1, verbose=0)).run().e_tot

def h2_triplet(r):
    mol = gto.M(atom=[("H", (0, 0, 0)), ("H", (0, 0, r))], unit="Bohr", basis="cc-pvtz", spin=2, verbose=0)
    return fci.FCI(scf.ROHF(mol).run()).kernel()[0] - 2 * E_atom

print("r (a0)   Sato's unbound curve (eV)   computed triplet (eV)")
for r in (1.4, 2.0, 3.0, 4.0):
    print(f"{r:.1f}      {unbound(r, **H2) * EV:6.2f}                      {h2_triplet(r) * EV:6.2f}")
```

- **The right shape, 15 to 20% too high** at bonding distances and more beyond. It is a guess, and the constant $k$ has to absorb its error.

Now the surface. The constant $k$ moves the barrier:

```{code-cell} python
def saddle(k):
    """Saddle point of the symmetric surface: the lowest point of the diagonal r1 = r2."""
    V = on_a_line(leps, k=(k, k, k))
    best = minimize_scalar(lambda r: V(r, r), bounds=(1.3, 2.4), method="bounded")
    return best.x, (best.fun - E_reactants) * EV

constants = np.linspace(0, 0.25, 26)
barriers = np.array([saddle(k)[1] for k in constants])
k_fit = brentq(lambda k: saddle(k)[1] - 9.61 * EV / KCAL, 0.05, 0.2)
print(f"k = 0.13: saddle at r1 = r2 = {saddle(0.13)[0]:.3f} a0, barrier {saddle(0.13)[1]:.3f} eV = {saddle(0.13)[1] * KCAL / EV:.1f} kcal/mol")
print(f"the modern barrier, 9.61 kcal/mol, needs k = {k_fit:.3f}")
print(f"the saddle is then at r1 = r2 = {saddle(k_fit)[0]:.3f} a0 (modern value 1.757)")
```

For a check that does not lean on other people's numbers, compute the energy by full configuration interaction at the geometries along Sato's valley floor:

```{code-cell} python
def h3(r1, r2, angle=180.0):
    """Three H atoms by full CI (hartree). `angle` is A-B-C in degrees."""
    a = np.deg2rad(angle)
    mol = gto.M(atom=[("H", (-r1, 0, 0)), ("H", (0, 0, 0)), ("H", (-r2 * np.cos(a), r2 * np.sin(a), 0))],
                unit="Bohr", basis="cc-pvdz", spin=1, verbose=0)
    return fci.FCI(scf.ROHF(mol).run()).kernel()[0]

V_sato = on_a_line(leps)
floor_sato = valley_floor(V_sato, difference)
profile_sato = (V_sato(*floor_sato) - E_reactants) * EV

sample = slice(20, 261, 10)                        # 25 geometries along the floor
computed = np.array([h3(r1, r2) for r1, r2 in zip(floor_sato[0][sample], floor_sato[1][sample])])
computed = (computed - h3(1.40, 12.0)) * EV        # zero: H2 at its bond length, H far away
```

```{code-cell} python
:tags: [hide-input]

fig, axes = plt.subplots(1, 3, figsize=(8.4, 3.1), gridspec_kw={"width_ratios": [1, 1.1, 0.9]})
draw_map(axes[0], V_sato, E_reactants, floor_sato)
axes[0].plot(saddle(0.13)[0], saddle(0.13)[0], "x", color=CARDINAL, ms=8, mew=2.2)
ax = axes[1]
ax.plot(difference, profile_ep, color=GRAY, lw=1.8, label="Eyring and Polanyi")
ax.plot(difference, profile_sato, color=PURPLE, lw=2.2, label="Sato, $k = 0.13$")
ax.plot(difference[sample], computed, "o", color="k", ms=3.5, label="full CI")
ax.set_xlabel("$r_1 - r_2$ ($a_0$)")
ax.set_ylabel("energy along the floor (eV)")
ax.set_xlim(-3, 3)
ax.set_ylim(-0.05, 0.8)
ax.legend(frameon=False, fontsize=7.5, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
ax = axes[2]
ax.plot(constants, barriers, color=PURPLE, lw=2.2)
ax.axhline(9.61 * EV / KCAL, color="k", lw=1, ls="--")
ax.plot(k_fit, 9.61 * EV / KCAL, "o", color=CARDINAL)
ax.set_xlabel("Sato's constant $k$")
ax.set_ylabel("barrier (eV)")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **One saddle, no lake.** With the unbound curve in the formula the basin is gone.
- **One constant sets the barrier.** Each step of 0.01 in $k$ changes it by about 1 kcal/mol. Fitted to the modern barrier, $k = 0.136$ puts the saddle at 1.76 $a_0$, where the best calculations find it. The position was not fitted.
- **Along the whole path** the formula stays close to the full CI points. Its pass is a little narrower than the computed one.
- **Why it works**: London's formula has the right physics of three electrons that cannot all pair, and the Morse constants carry the accuracy of the measured spectrum.

The formula covers every arrangement of the three atoms. Bend the line at the saddle distances:

```{code-cell} python
r_s = saddle(0.13)[0]
print("angle A-B-C   LEPS (eV)   full CI (eV)")
for angle in (180, 150, 120, 90):
    r_ac = np.sqrt(2 * r_s**2 * (1 - np.cos(np.deg2rad(angle))))
    print(f"{angle:5d}         {(leps(r_s, r_s, r_ac) - E_reactants) * EV:5.2f}       {(h3(r_s, r_s, angle) - h3(1.40, 12.0)) * EV:5.2f}")
```

- **The straight line is the easy way in**, in the formula and in the full calculation. This is why the H + H$_2$ lab could keep the atoms on a line.

## Experiment 3: a reaction that releases energy

H + H$_2$ gives back what it started with. For F + H$_2$ $\to$ HF + H the new bond (6.12 eV) is stronger than the old one (4.75 eV), and 1.4 eV is set free. Each pair now has its own Morse curve and its own constant $k$. The two values below are chosen to give the low barrier this reaction is known to have; they are fitted, not derived.

```{code-cell} python
HF = morse(6.123, 0.917, 2.219)
m_H, m_F = 1.00783 * AMU, 18.9984 * AMU

def V_fhh(r1, r2):
    """F, H, H on a line: r1 from F to the middle H, r2 between the two H."""
    return leps(r1, r2, r1 + r2, AB=HF, BC=H2, AC=HF, k=(0.167, 0.106, 0.167))

E_start, E_end = -H2["D"], -HF["D"]                # F + H2 and HF + H
r1_grid, r2_grid = np.linspace(2.2, 6, 381), np.linspace(1.0, 3.0, 401)
ridge = np.array([V_fhh(r1, r2_grid).min() for r1 in r1_grid])           # floor of the entrance valley
r1_top = r1_grid[np.argmax(ridge)]
r2_top = r2_grid[np.argmin(V_fhh(r1_top, r2_grid))]

print(f"energy released: {(E_start - E_end) * EV:.2f} eV")
print(f"barrier: {(ridge.max() - E_start) * EV:.3f} eV = {(ridge.max() - E_start) * KCAL:.1f} kcal/mol at r(F-H) = {r1_top:.2f} a0, r(H-H) = {r2_top:.2f} a0")
print(f"bond lengths: HF {HF['r_e']:.2f} a0, H2 {H2['r_e']:.2f} a0")
```

The barrier is met while F is still far away and the H$_2$ bond has hardly stretched: an **early barrier**, in the entrance valley. All of the 1.4 eV is released after it, on the way down into the valley of the products.

Trajectories as in the H + H$_2$ lab: Newton's equations on the surface, the molecule given its zero-point vibration, a set of collisions that differ in the phase of that vibration. The function is written for any atom A meeting any molecule BC on a line.

```{code-cell} python
def ladder(curve, mu):
    """Vibrational constants of a Morse curve for reduced mass mu: E_v = w (v + 1/2) - wx (v + 1/2)^2."""
    return curve["beta"] * np.sqrt(2 * curve["D"] / mu), curve["beta"]**2 / (2 * mu)

def collide(V, masses, molecule, product, E_coll, quanta=0, phases=60, dt=4.0, steps=30000):
    """A + BC(v = quanta) on a line at collision energy E_coll (eV). V(r1, r2): r1 is A-B, r2 is B-C.
    Returns the paths r1(t), r2(t), which collisions reacted, and the vibrational energy of AB."""
    m_a, m_b, m_c = masses
    total, pair = m_a + m_b + m_c, m_b + m_c
    w, wx = ladder(molecule, m_b * m_c / pair)
    E_vib = w * (quanta + 0.5) - wx * (quanta + 0.5)**2
    period = 2 * np.pi / (w - 2 * wx * (quanta + 0.5))
    v_rel = np.sqrt(2 * E_coll / EV / (m_a * pair / total))               # speed of approach
    u = np.sqrt(2 * E_vib / (m_b * m_c / pair))                           # speed of the vibration at r_e
    start = 7.0 + (np.arange(phases) + 0.5) / phases * v_rel * period     # one period of starting points
    x = np.array([-start, np.zeros(phases), np.full(phases, molecule["r_e"])])
    v = np.array([np.full(phases, v_rel * pair / total),
                  np.full(phases, -v_rel * m_a / total - u * m_c / pair),
                  np.full(phases, -v_rel * m_a / total + u * m_b / pair)])
    m, h = np.array(masses)[:, None], 1e-4

    def forces(x):
        r1, r2 = x[1] - x[0], x[2] - x[1]
        g1 = (V(r1 + h, r2) - V(r1 - h, r2)) / (2 * h)                    # slopes of the surface
        g2 = (V(r1, r2 + h) - V(r1, r2 - h)) / (2 * h)
        return np.array([g1, g2 - g1, -g2])

    path, F = [x.copy()], forces(x)
    for step in range(steps):                                             # velocity Verlet
        v += 0.5 * dt * F / m
        x += dt * v
        F = forces(x)
        v += 0.5 * dt * F / m
        if step % 5 == 0:
            path.append(x.copy())
        if step > 300 and np.all(np.maximum(x[1] - x[0], x[2] - x[1]) > 9.0):
            break
    path = np.array(path)
    r1, r2 = x[1] - x[0], x[2] - x[1]
    reacted = r2 > r1                                                     # C has left, AB is the molecule
    mu_ab = m_a * m_b / (m_a + m_b)
    E_product = 0.5 * mu_ab * (v[1] - v[0])**2 + bound(r1, **product) + product["D"]
    return path[:, 1] - path[:, 0], path[:, 2] - path[:, 1], reacted, E_product

def quantum_number(E_vib, curve, mu):
    """The vibrational quantum number (not rounded) of a Morse oscillator with energy E_vib."""
    w, wx = ladder(curve, mu)
    return (w - np.sqrt(np.maximum(w**2 - 4 * wx * E_vib, 0))) / (2 * wx) - 0.5
```

```{code-cell} python
mu_HF = m_H * m_F / (m_H + m_F)
E_coll = 0.10                                      # eV
path1, path2, reacted, E_vib = collide(V_fhh, (m_F, m_H, m_H), H2, HF, E_coll, phases=300)

available = E_coll / EV + ladder(H2, m_H / 2)[0] / 2 + (E_start - E_end)   # collision + zero point + released
v_product = quantum_number(E_vib[reacted], HF, mu_HF)

print(f"{reacted.mean():.0%} of the collisions react")
print(f"energy available to the products: {available * EV:.2f} eV")
print(f"share that ends up as vibration of HF: {E_vib[reacted].mean() / available:.0%}")
print("HF formed in v' = 0, 1, 2, 3, 4:", np.bincount(np.round(v_product).astype(int), minlength=5))
```

```{code-cell} python
:tags: [hide-input]

one = np.argmax(reacted)                           # the first collision that reacts
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.5), gridspec_kw={"width_ratios": [1, 0.9]})
fine1, fine2 = np.linspace(1.2, 6.5, 240), np.linspace(1.0, 6.5, 240)
R1, R2 = np.meshgrid(fine1, fine2, indexing="ij")
Z = (V_fhh(R1, R2) - E_start) * EV
ax.contourf(R1, R2, Z, levels=np.arange(-1.4, 1.61, 0.2), cmap="Greys", extend="max", alpha=0.6)
ax.contour(R1, R2, Z, levels=np.arange(-1.4, 1.61, 0.2), colors="k", linewidths=0.4, linestyles="solid")
ax.plot(path1[:, one], path2[:, one], color=TEAL, lw=1.3)
ax.plot(r1_top, r2_top, "x", color=CARDINAL, ms=8, mew=2.2)
ax.set_xlim(1.2, 6.5)
ax.set_ylim(1.0, 6.5)
ax.set_xlabel("$r_1$, F to H ($a_0$)")
ax.set_ylabel("$r_2$, H to H ($a_0$)")
ax.text(4.9, 2.75, "F + H$_2$", color="white", ha="center")
ax.text(3.3, 5.3, "HF + H", color="white", rotation=90, va="center")
ax.set_aspect("equal")
ax2.hist(v_product, bins=np.arange(-0.5, 5.6, 0.25), color=TEAL)
ax2.set_xlabel("vibrational quantum number $v'$ of HF")
ax2.set_ylabel("collisions")
ax2.set_xticks(range(6))
ax2.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

- **A gentle swing in, a wide swing out.** The trajectory (teal) comes along the entrance valley with the small zero-point vibration of H$_2$, passes the barrier (red cross), and then swings from wall to wall of the product valley. The energy is released while F and H are still approaching each other, and it goes into the new bond.
- **HF is born vibrating**: most of the available energy becomes vibration, and the molecules come out in $v' = 2$ and $3$, hardly any in $v' = 0$ or $1$. Experiments find the same order, $v' = 2$ most populated, then 3, then 1, with about two-thirds of the energy in vibration. Atoms kept on a line exaggerate the share.
- **More molecules in a higher level than in a lower one** is a population inversion, the condition for a laser. The HF chemical laser runs on this reaction.

## Experiment 4: the same reaction backwards

Run the film in reverse: H + HF $\to$ H$_2$ + F. Now the reaction costs 1.4 eV, and the barrier is at the far end, in the exit valley: a **late barrier**. The atoms have the same surface under them; only the starting valley changes.

There are two ways to bring the energy: as speed of the incoming atom, or as vibration of HF. Give the collision the same total energy in different ways:

```{code-cell} python
V_hhf = lambda r1, r2: V_fhh(r2, r1)               # atoms in the order H, H, F: r1 is H-H, r2 is H-F
w_HF, wx_HF = ladder(HF, mu_HF)
E_levels = np.array([w_HF * (v + 0.5) - wx_HF * (v + 0.5)**2 for v in range(5)]) * EV

total = 1.80                                       # eV above the bottom of the HF well
print(f"the reaction costs {(E_start - E_end) * EV:.2f} eV, the barrier is at {(ridge.max() - E_end) * EV:.2f} eV")
print(f"total energy {total} eV, shared between vibration and the speed of the H atom:")
for v in range(4):
    speed = total - E_levels[v]
    reacted = collide(V_hhf, (m_H, m_H, m_F), HF, H2, speed, quanta=v)[2]
    print(f"   HF in v = {v} ({E_levels[v]:.2f} eV) + {speed:.2f} eV of speed:   {reacted.mean():4.0%} react")
```

```{code-cell} python
speeds = np.linspace(0.05, 2.45, 17)
chance = np.array([[collide(V_hhf, (m_H, m_H, m_F), HF, H2, E, quanta=v, phases=40)[2].mean() for E in speeds]
                   for v in range(5)])
```

```{code-cell} python
:tags: [hide-input]

fig, ax = plt.subplots(figsize=(6.4, 3.6))
shades = ["#b9c0c6", GRAY, "#8fc3d1", TEAL, PURPLE]
for v in range(5):
    ax.plot(speeds + E_levels[v], chance[v], "o-", color=shades[v], ms=3, lw=1.8, label=f"HF in $v$ = {v}")
ax.axvline((ridge.max() - E_end) * EV, color=CARDINAL, lw=1, ls="--")
ax.set_xlabel("total energy: vibration + speed (eV)")
ax.set_ylabel("fraction of collisions that react")
ax.set_ylim(-0.03, 1)
ax.legend(frameon=False, fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

The dashed line is the top of the barrier. Each curve starts at the vibrational energy of its level and adds speed.

- **Speed alone does not do it.** HF in $v = 0$ or $1$ never reacts in these runs, even when the H atom brings twice the energy the barrier needs.
- **Vibration does.** With the same 1.8 eV mostly in the HF bond ($v = 3$), about half of the collisions react.
- **Slow is best.** Each vibrating level reacts in a window just above its own energy, with little speed added. A faster atom reacts less, and only above 3 eV does reaction return. Atoms held on a line make these windows sharper than they are in three dimensions.
- **Why**: at a late barrier the path over the top runs along the stretching H-F bond. A fast atom runs straight up the wall at the end of the entrance valley and is thrown back; a stretching bond is already moving in the right direction.

| | barrier in the entrance valley (early) | barrier in the exit valley (late) |
|---|---|---|
| typical of | reactions that release energy | reactions that cost energy |
| energy that gets over it | speed of approach | vibration of the reactant |
| products come out | vibrating | moving fast |
| here | F + H$_2$ | H + HF |

These are **Polanyi's rules** [@polanyi1972]. John Polanyi, the son of Michael, found them from experiments on the infrared light given off by newborn molecules and from trajectories on LEPS surfaces like this one, and shared the 1986 Nobel Prize in Chemistry for the work.

## What the formula gave

- **A surface from two-atom data.** No three-atom calculation went into Experiments 1 to 4, only Morse constants and one or two values of $k$.
- **The concepts came first**: valleys, the saddle point, the activation energy as the height of a pass, early and late barriers. Transition-state theory (1935) was built on Eyring and Polanyi's picture, three decades before computers could follow trajectories across such a surface [@karplus1965] and longer still before they could compute one accurately from first principles.
- **Its limits**: three atoms with one active electron each, and constants that must be fitted. Modern surfaces are interpolated from thousands of accurate calculations, or learned from them by a neural network. The questions put to them are the ones in this lab.

## Your turn

1. **Lake Eyring.** Recompute Experiment 1 with `coulomb` = 0.05, 0.10, 0.20 and 0.25 (`on_a_line(eyring_polanyi, coulomb=0.20)`). How do the height of the path and the depth of the basin change? Is there any value that gives one clean saddle?
2. **The reaction H + H$_2$ on Sato's surface.** Use `collide(on_a_line(leps), (m_H, m_H, m_H), H2, H2, E)` for collision energies from 0.2 to 1.0 eV and find the threshold. The surface computed in the H + H$_2$ lab gave 0.35 eV, with a barrier of 0.44 eV.
3. **Deuterium.** Replace H$_2$ by D$_2$ (mass 2.01410 `AMU`; same surface, same Morse constants) in Experiment 3. Which levels of DF are populated now? The energy released is nearly the same: what changed?
4. **Does vibration help the forward reaction?** Run F + H$_2$ with `quanta=0` and with `quanta=1` at collision energies of 0.03 and 0.10 eV. Does the extra half eV of vibration raise the fraction that reacts across the early barrier? Where does it end up?
5. **Too much speed.** In Experiment 4 extra speed spoils even the reaction of vibrating HF: follow the $v = 3$ curve to higher energy. Plot one trajectory that fails (`collide(V_hhf, (m_H, m_H, m_F), HF, H2, 1.2, quanta=3)`, the paths are the first two results) on the map of Experiment 3 with its axes exchanged, and describe what the H atom does.
