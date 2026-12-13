---
kernelspec:
  name: python3
  display_name: Python 3
---

# Classical Background: Hamiltonians and Populations

:::{note} **What you will learn**

- **Newton's mechanics describes motion with forces.** $F = ma$ predicts trajectories once you know the forces and the starting conditions.
- **The Hamiltonian reformulation describes motion with energy.** The same physics is repackaged around the total energy $H = T + V$ and the pair of variables position $q$ and momentum $p$.
- **Phase space is the natural arena.** A classical state is a single point $(q, p)$, and its motion traces a curve of constant energy.
- **The Hamiltonian is the doorway to quantum mechanics.** Replacing position and momentum by operators turns $H$ into the quantum Hamiltonian $\hat H$ and Hamilton's equations into the Schrödinger equation.
- **Many molecules share energy by the Boltzmann distribution.** The probability of a state of energy $E$ falls off as $e^{-E/k_BT}$, which sets how levels are populated and how strong each spectral line is.
:::

Before quantum mechanics we need one idea from classical physics done properly: the **Hamiltonian**. Newton's laws are what you learned first, but quantum mechanics is not built on forces. It is built on energy, on the variables position and momentum, and on a bracket that becomes the commutator. This page explains why we reformulate classical mechanics and how that reformulation hands us the Schrödinger equation.

## Newton's mechanics

Newton's second law says a force changes a particle's momentum:

:::{important} **Newton's second law**

$$
F = ma = m\frac{d^2 x}{dt^2}
$$
:::

Give the force and the initial position and velocity, and the trajectory $x(t)$ is fixed for all time. For a mass on a spring the force is $F = -kx$, giving oscillation $x(t) = A\cos(\omega t)$ with $\omega = \sqrt{k/m}$.

Two quantities organize the motion. The **kinetic energy** $T = \tfrac{1}{2}mv^2$ and the **potential energy** $V(x)$, whose negative slope is the force, $F = -dV/dx$. Their sum, the **total energy**, stays constant as the particle moves:

$$
E = T + V = \tfrac{1}{2}mv^2 + V(x) = \text{constant}.
$$

Newton's picture is intuitive, but it is awkward for quantum mechanics: it centers on force, a vector that is hard to generalize to abstract coordinates, and it hides the energy, which is the quantity quantum mechanics actually quantizes. We want a formulation built directly on energy.

## The Hamiltonian reformulation

The trick is to stop using position and velocity, and instead use position $q$ and **momentum** $p = mv$ as the two independent variables. The **Hamiltonian** is the total energy written in terms of these:

:::{important} **The Hamiltonian**

$$
H(q, p) = T + V = \frac{p^2}{2m} + V(q)
$$
:::

All of the dynamics now follows from a single, strikingly symmetric pair of first-order equations:

:::{important} **Hamilton's equations of motion**

$$
\frac{dq}{dt} = \frac{\partial H}{\partial p}, \qquad
\frac{dp}{dt} = -\frac{\partial H}{\partial q}
$$
:::

The first equation just restates $p = m\dot q$; the second reproduces Newton's law, since $-\partial H/\partial q = -dV/dq = F$. So Hamilton's equations contain exactly the same physics as $F = ma$, only now written symmetrically in $q$ and $p$ and driven entirely by the energy function $H$.

:::{tip} **Where the Lagrangian fits**
:class: dropdown

Between Newton and Hamilton sits the **Lagrangian** $L = T - V$, whose Euler-Lagrange equation $\frac{d}{dt}\frac{\partial L}{\partial \dot q} = \frac{\partial L}{\partial q}$ follows from the **principle of least action**: the actual path makes the action $S = \int L\,dt$ stationary. The Hamiltonian is obtained from the Lagrangian by switching from velocity $\dot q$ to momentum $p = \partial L/\partial \dot q$. We go straight to the Hamiltonian because it, not the Lagrangian, is what quantum mechanics quantizes. The least-action idea does return in Feynman's path-integral formulation.
:::

## Phase space

In the Hamiltonian picture a complete classical state is a single point $(q, p)$ in **phase space**, the plane of position versus momentum. As time runs, the point moves along a curve, and because energy is conserved that curve is a contour of constant $H$.

For the harmonic oscillator $H = \frac{p^2}{2m} + \frac{1}{2}m\omega^2 q^2$, the constant-energy contours are **ellipses**. A low-energy state traces a small ellipse near the origin; higher energy means a bigger ellipse.

```{code-cell} python
:tags: [hide-input]
import numpy as np
import matplotlib.pyplot as plt

m, omega = 1.0, 1.0
q = np.linspace(-3, 3, 400)
p = np.linspace(-3, 3, 400)
Q, P = np.meshgrid(q, p)
H = P**2 / (2 * m) + 0.5 * m * omega**2 * Q**2

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

# Phase-space energy contours (ellipses)
levels = [0.2, 0.5, 1.0, 1.8, 2.8]
cs = axes[0].contour(Q, P, H, levels=levels, cmap='viridis')
axes[0].clabel(cs, fmt='E=%.1f', fontsize=8)
# One trajectory, arrow shows clockwise flow
E = 1.0
theta = np.linspace(0, 2 * np.pi, 200)
axes[0].plot(np.sqrt(2 * E) * np.cos(theta), np.sqrt(2 * E) * np.sin(theta), 'k', lw=1)
axes[0].annotate('', xy=(np.sqrt(2 * E) * np.cos(0.3), np.sqrt(2 * E) * np.sin(0.3)),
                 xytext=(np.sqrt(2 * E), 0.0),
                 arrowprops=dict(arrowstyle='->', color='k'))
axes[0].set_xlabel('position q')
axes[0].set_ylabel('momentum p')
axes[0].set_aspect('equal')
axes[0].set_title('Fig.1a Phase space: energy contours are ellipses')

# Time view: position and momentum oscillate, 90 deg out of phase
t = np.linspace(0, 4 * np.pi, 400)
axes[1].plot(t, np.sqrt(2 * E) * np.cos(t), color='#2e4057', lw=2, label='q(t)')
axes[1].plot(t, -np.sqrt(2 * E) * np.sin(t), color='#d1495b', lw=2, label='p(t)')
axes[1].axhline(0, color='gray', lw=0.6)
axes[1].set_xlabel('time t')
axes[1].legend(fontsize=9)
axes[1].set_title('Fig.1b Newton view: q and p oscillate in time')

plt.tight_layout()
plt.show()
```

The two panels are the same motion in two languages: Hamilton's phase-space ellipse (left) and Newton's time trajectories (right). Quantum mechanics will replace the sharp phase-space point with a spread-out probability cloud, because position and momentum can no longer be pinned down at once.

## Why the Hamiltonian is the bridge to quantum mechanics

Three features of the Hamiltonian formulation carry over almost verbatim into quantum mechanics.

**Energy is the central object.** Quantum mechanics quantizes energy, and $H$ is the energy. The quantum Hamiltonian $\hat H$ is what appears in the Schrödinger equation, and its eigenvalues are the allowed energy levels.

**States and observables.** A classical observable is any function of $(q, p)$: position is $q$, momentum is $p$, energy is $H(q,p)$. In quantum mechanics each becomes an **operator**, and the recipe (called canonical quantization) is direct:

:::{important} **Canonical quantization**

$$
q \;\to\; \hat x = x, \qquad
p \;\to\; \hat p = -i\hbar\frac{\partial}{\partial x},
$$

$$
H = \frac{p^2}{2m} + V(q) \;\to\;
\hat H = -\frac{\hbar^2}{2m}\frac{\partial^2}{\partial x^2} + V(x).
$$
:::

Feeding this $\hat H$ into $i\hbar\,\partial_t\Psi = \hat H\Psi$ gives the Schrödinger equation. The classical Hamiltonian literally becomes the quantum Hamiltonian by substituting operators for $q$ and $p$.

**The Poisson bracket becomes the commutator.** Classical mechanics has a bracket that measures how two observables co-vary,

$$
\{A, B\} = \frac{\partial A}{\partial q}\frac{\partial B}{\partial p} - \frac{\partial A}{\partial p}\frac{\partial B}{\partial q},
\qquad \text{so}\quad \{q, p\} = 1.
$$

Quantization promotes this bracket to the **commutator** through the rule $\{A,B\} \to \frac{1}{i\hbar}[\hat A, \hat B]$, which turns $\{q,p\}=1$ into

:::{important} **The canonical commutation relation**

$$
[\hat x, \hat p] = \hat x\hat p - \hat p\hat x = i\hbar
$$
:::

This single non-zero commutator is the seed of the uncertainty principle: because $\hat x$ and $\hat p$ do not commute, no state can have a definite position and a definite momentum at the same time. [Operators 2](../ch03/05-hermitian-operators-and-commutators.md) shows why non-commuting operators behave this way; here we see where that particular commutator comes from.

:::{note} **Example: the harmonic oscillator, classical to quantum**

Classically $H = \frac{p^2}{2m} + \frac{1}{2}m\omega^2 x^2$, with any energy $E \geq 0$ allowed and phase-space ellipses of any size. Quantizing with $p \to -i\hbar\,\partial_x$ gives

$$
\hat H = -\frac{\hbar^2}{2m}\frac{d^2}{dx^2} + \frac{1}{2}m\omega^2 x^2,
$$

whose eigenvalues are the discrete ladder $E_n = \hbar\omega\left(n + \tfrac{1}{2}\right)$. Same Hamiltonian, but the commutator $[\hat x,\hat p]=i\hbar$ forces the energy to come in quantized steps with a nonzero ground state. This is the model system you meet in Chapter 4.
:::

## Many molecules: temperature and populations

Chemistry deals with moles of molecules, so one more piece of classical physics is needed: how many particles share energy at a temperature $T$.

### The equipartition theorem

In a gas at temperature $T$, energy is constantly traded among the particles. The **equipartition theorem** says that in the classical world each independent quadratic term in the energy (each $\tfrac{1}{2}mv_x^2$, each $\tfrac{1}{2}kx^2$) carries, on average,

:::{important} **Equipartition theorem**

$$
\langle E \rangle = \tfrac{1}{2}k_BT \quad\text{per quadratic degree of freedom,}
$$

where $k_B = 1.381\times10^{-23}\ \text{J/K}$ is Boltzmann's constant.
:::

A single atom moving in three dimensions has three such terms, giving $\langle E\rangle = \tfrac{3}{2}k_BT$, the familiar kinetic energy of an ideal gas. A classical oscillator has one kinetic and one potential term, so $\langle E\rangle = k_BT$. That result, an average energy $k_BT$ per oscillator whatever its frequency, is what fails for blackbody radiation: [Lecture 1.2](../ch01/02-the-need-for-quantization.md) tells that story.

### The Boltzmann distribution

When a system can occupy states of different energy while in contact with a thermal bath at temperature $T$, the probability of a given state is not uniform. High-energy states are exponentially less likely:

:::{important} **Boltzmann distribution**

$$
P_i = \frac{e^{-E_i/k_BT}}{Z}, \qquad Z = \sum_j e^{-E_j/k_BT}
$$

The normalizing sum $Z$ is the **partition function**.
:::

The ratio of populations of two levels depends only on their energy gap and the temperature:

$$
\frac{P_2}{P_1} = e^{-(E_2 - E_1)/k_BT}.
$$

At low temperature almost everything sits in the ground state; as $T$ rises, higher levels fill in. The plot shows the populations of an evenly spaced ladder of levels at three temperatures.

```{code-cell} python
:tags: [hide-input]
import numpy as np
import matplotlib.pyplot as plt

n = np.arange(0, 8)          # energy levels, E_n = n * eps
fig, ax = plt.subplots(figsize=(7, 4))

width = 0.25
for j, (kT, c) in enumerate(zip([0.5, 1.0, 3.0], ['#66a182', '#edae49', '#d1495b'])):
    weights = np.exp(-n / kT)
    P = weights / weights.sum()          # normalized populations
    ax.bar(n + (j - 1) * width, P, width=width, color=c,
           label=fr'$k_BT/\epsilon$ = {kT}')

ax.set_xlabel(r'energy level $n$  ($E_n = n\,\epsilon$)')
ax.set_ylabel('population fraction')
ax.set_title('Fig.2 Boltzmann populations: higher T spreads molecules up the ladder')
ax.legend(fontsize=9)
plt.tight_layout()
plt.show()
```

This is the classical statistical backdrop. Quantum mechanics keeps the Boltzmann factor intact but insists the energies $E_i$ are the discrete eigenvalues of $\hat H$, which is why populations are the bridge from quantized levels to measurable intensities.

### Populations and spectroscopy

The Boltzmann distribution sets what you see in a spectrum. A molecule can only absorb light from a level it currently occupies, so the **intensity of a spectral line is proportional to the population of its starting level**. Two consequences run through Chapter 4:

- **Vibrations** ([Lecture 4.3](../ch04/03-molecular-vibrations.md)). Vibrational spacings are large compared with $k_BT$ at room temperature, so almost all molecules sit in the ground vibrational state. Infrared absorption therefore starts overwhelmingly from $v = 0$.
- **Rotations** ([Lecture 4.5](../ch04/05-rigid-rotor.md)). Rotational spacings are small compared with $k_BT$, so many rotational levels are populated. The intensity envelope of a rotational spectrum traces the Boltzmann population across the levels, peaking at an intermediate $J$ and then falling.

Quantized energies come from solving the Schrodinger equation; how strongly each level shows up comes from statistics.

## Problems

### Problem 1: Recover Newton from Hamilton

For $H = \frac{p^2}{2m} + V(q)$, apply Hamilton's equations and show they combine into $m\ddot q = -dV/dq$.

:::{admonition} **Solution**
:class: dropdown solution

$\dot q = \partial H/\partial p = p/m$, so $p = m\dot q$. And $\dot p = -\partial H/\partial q = -dV/dq$. Differentiating the first and substituting gives $m\ddot q = \dot p = -dV/dq$, which is Newton's law with $F = -dV/dq$.
:::

### Problem 2: Hamiltonian of a falling body

Write the Hamiltonian for a mass $m$ in a uniform gravitational field, $V(z) = mgz$, and use Hamilton's equations to find $\dot p$.

:::{admonition} **Solution**
:class: dropdown solution

$$
H = \frac{p^2}{2m} + mgz, \qquad \dot p = -\frac{\partial H}{\partial z} = -mg.
$$

The momentum decreases at a constant rate, which is exactly $F = -mg$.
:::

### Problem 3: Phase-space area

The harmonic-oscillator ellipse $\frac{p^2}{2m} + \frac{1}{2}m\omega^2 q^2 = E$ has semi-axes $\sqrt{2mE}$ in $p$ and $\sqrt{2E/m\omega^2}$ in $q$. Show its enclosed area is $2\pi E/\omega$.

:::{admonition} **Solution**
:class: dropdown solution

The area of an ellipse is $\pi \times (\text{semi-axis}_1)\times(\text{semi-axis}_2)$:

$$
\pi\sqrt{2mE}\,\sqrt{\frac{2E}{m\omega^2}} = \pi\cdot\frac{2E}{\omega} = \frac{2\pi E}{\omega}.
$$

Setting this area equal to $nh$ is the old Bohr-Sommerfeld quantization rule, and it reproduces $E_n = n\hbar\omega$.
:::

### Problem 4: A Poisson bracket

Compute $\{q, H\}$ for $H = \frac{p^2}{2m} + V(q)$ and interpret the result.

:::{admonition} **Solution**
:class: dropdown solution

$$
\{q, H\} = \frac{\partial q}{\partial q}\frac{\partial H}{\partial p} - \frac{\partial q}{\partial p}\frac{\partial H}{\partial q} = \frac{p}{m} = \dot q.
$$

The bracket with the Hamiltonian generates time evolution, the classical shadow of $\dot{\hat A} = \frac{i}{\hbar}[\hat H, \hat A]$ in quantum mechanics.
:::

### Problem 5: Quantize a free particle

Apply canonical quantization to the free-particle Hamiltonian $H = p^2/2m$ (no potential) and write the resulting $\hat H$ and time-independent Schrödinger equation.

### Problem 6: Check the commutator

Using $\hat p = -i\hbar\,d/dx$, act with $[\hat x, \hat p]$ on a test function $f(x)$ and confirm that $[\hat x, \hat p]f = i\hbar f$.

### Problem 7: Energy conservation

Show from Hamilton's equations that $dH/dt = 0$ whenever $H$ has no explicit time dependence, so the total energy is conserved.

### Problem 8: Population ratio

Two levels are separated by $\Delta E = k_BT$. What is the population of the upper level relative to the lower?

:::{admonition} **Solution**
:class: dropdown solution

$$
\frac{P_2}{P_1} = e^{-\Delta E/k_BT} = e^{-1} \approx 0.37.
$$

About 37 percent as many molecules occupy the upper level.
:::

### Problem 9: Vibrational population

A vibration has $h\nu = 5 k_BT$ at room temperature. Estimate the fraction of molecules in the first excited vibrational state, and comment on why infrared absorption starts from the ground state.

### Problem 10: Partition function of a two-level system

Write the partition function $Z$ for a system with levels at $0$ and $\epsilon$, and find the average energy $\langle E\rangle = \epsilon\, e^{-\epsilon/k_BT}/Z$ in the limits $T\to 0$ and $T\to\infty$.
