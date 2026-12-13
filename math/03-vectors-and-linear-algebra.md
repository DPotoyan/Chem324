---
kernelspec:
  name: python3
  display_name: Python 3
---

# Vectors, Matrices and Operators

:::{note} **What you will learn**

- **Vectors as arrays of numbers.** A vector is an ordered list of components that describes the state of a system, and any vector is a linear combination of basis vectors.
- **Inner products, norms, and orthogonality.** The dot product measures shared direction; orthonormal vectors are normalized and mutually perpendicular.
- **Linear systems as matrix equations.** A system $A\mathbf{x} = \mathbf{b}$ is solved compactly by matrix inversion.
- **Eigenvalues and eigenvectors.** Special vectors that a matrix only rescales. In quantum mechanics eigenvalues are the measurable observables and eigenvectors the states with definite outcomes.
- **The geometric action of matrices.** Matrices stretch, rotate, shear, and scale vectors, and each effect can be pictured.
- **A matrix in new axes.** Turning the axes changes the entries of a matrix but not what it does; in the axes of its eigenvectors it is diagonal, with the eigenvalues on the diagonal.
- **Hermitian and unitary matrices.** Hermitian matrices have real eigenvalues and perpendicular eigenvectors, and stand for observables. Unitary matrices keep lengths, and stand for time evolution.
- **Operators on larger grids.** A two-dimensional operator is assembled from one-dimensional matrices, and it stays sparse.
:::

Linear algebra is the backbone of quantum mechanics. States are vectors, observables are matrices, and measurement outcomes are eigenvalues. Everything that follows in the course is, at bottom, an eigenvalue problem in a vector space. This page builds that vocabulary from the 2D picture up.

## Vectors

### What is a vector?

A **vector** is an ordered collection of numbers describing the state or configuration of a system:

- $a = (-2, 8)$, a 2D vector,
- $e_1 = (1, 0)$ and $e_2 = (0, 1)$, unit vectors along the axes,
- $b = (1.34, 4.23, 5.98)$, a 3D vector,
- $c = (1, -2, 4i, 3 + 2i)$, a 4D vector with complex components,
- $f = (1, 2, 3, 4, 5, \ldots)$, an infinite-dimensional vector (a sequence).

Vectors may live in **real** or **complex** vector spaces depending on their components. In quantum mechanics the components are generally complex.

:::{tip} **Vectors as linear combinations of a basis**

Any vector in an $N$-dimensional space can be written as a linear combination of $N$ linearly independent **basis vectors**. In 2D, the perpendicular unit vectors $e_1$ and $e_2$ form a convenient basis:

$$
\vec{a} = a_1 e_1 + a_2 e_2 = \begin{pmatrix} a_1 \\ a_2 \end{pmatrix}.
$$

Choosing a rotated basis changes the *components*, but the vector itself is the same arrow in space.
:::

The plot shows a vector built as $\mathbf{v} = 2e_1 + 3e_2$, decomposed along the two basis directions.

```{code-cell} python
:tags: [hide-input]
import numpy as np
import matplotlib.pyplot as plt

e1 = np.array([1, 0])
e2 = np.array([0, 1])
v = 2 * e1 + 3 * e2

fig, ax = plt.subplots(figsize=(6, 5))
ax.set_xlim(-0.5, 3.5)
ax.set_ylim(-0.5, 3.5)
ax.set_aspect('equal')

ax.arrow(0, 0, *e1, head_width=0.1, color='gray', length_includes_head=True)
ax.arrow(0, 0, *e2, head_width=0.1, color='gray', length_includes_head=True)
ax.text(1.05, -0.25, r'$e_1$', fontsize=13)
ax.text(-0.28, 1.05, r'$e_2$', fontsize=13)

ax.arrow(0, 0, *v, head_width=0.15, color='#2e4057', length_includes_head=True)
ax.plot([0, v[0]], [v[1], v[1]], '--', color='gray')
ax.plot([v[0], v[0]], [0, v[1]], '--', color='gray')
ax.text(v[0] + 0.1, v[1] + 0.1, r'$\mathbf{v} = 2e_1 + 3e_2$', color='#2e4057', fontsize=13)

ax.axhline(0, color='black', lw=0.8)
ax.axvline(0, color='black', lw=0.8)
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_title('Fig.1 A vector as a linear combination of basis vectors')
plt.tight_layout()
plt.show()
```

### Inner products, norms, and orthogonality

The next natural operation multiplies two vectors into a **number** that measures how much they share a direction. Throughout this section, ${\color{orange} \vec a}$ is orange and ${\color{#3d81f6} \vec b}$ is blue, in every equation and every figure.

:::{note} **Definition: Dot product (computational form)**

For ${\color{orange} \vec a}, {\color{#3d81f6} \vec b}$ with $n$ components, the **dot product** (in quantum notation, the inner product $\langle {\color{orange} a} \mid {\color{#3d81f6} b} \rangle$) is the scalar

$$
{\color{orange} \vec a} \cdot {\color{#3d81f6} \vec b} =
{\color{orange} \begin{pmatrix} a_1 \\ a_2 \\ \vdots \\ a_n \end{pmatrix}} \cdot
{\color{#3d81f6} \begin{pmatrix} b_1 \\ b_2 \\ \vdots \\ b_n \end{pmatrix}}
= {\color{orange} a_1}{\color{#3d81f6} b_1} + {\color{orange} a_2}{\color{#3d81f6} b_2} + \cdots + {\color{orange} a_n}{\color{#3d81f6} b_n}.
$$
:::

A worked example, with every number wearing its vector's color. For ${\color{orange} \vec a = \begin{pmatrix} 6 \\ 2 \end{pmatrix}}$ and ${\color{#3d81f6} \vec b = \begin{pmatrix} 5 \\ -3 \end{pmatrix}}$:

$$
{\color{orange} \vec a} \cdot {\color{#3d81f6} \vec b} = ({\color{orange} 6})({\color{#3d81f6} 5}) + ({\color{orange} 2})({\color{#3d81f6} -3}) = 30 - 6 = 24.
$$

:::{note} **Definition: Dot product (geometric form)**

The same number can be computed from lengths and the angle $\theta$ between the vectors:

$$
{\color{orange} \vec a} \cdot {\color{#3d81f6} \vec b} = \|{\color{orange} \vec a}\| \, \|{\color{#3d81f6} \vec b}\| \cos\theta.
$$
:::

The two forms together are a machine for extracting angles from components. And the special case $\cos\theta = 0$ earns its own name:

:::{note} **Definition: Orthogonal vectors**

${\color{orange} \vec a}$ and ${\color{#3d81f6} \vec b}$ are **orthogonal** (perpendicular) if
${\color{orange} \vec a} \cdot {\color{#3d81f6} \vec b} = 0$.
:::

Vectors that are both orthogonal and normalized are **orthonormal**, compactly written with the Kronecker delta:

$$
\langle e_i \mid e_j \rangle = \delta_{ij} =
\begin{cases} 1 & i = j \\ 0 & i \neq j \end{cases}.
$$

The **norm** is the square root of a vector's inner product with itself, giving its length:

$$
\langle a \mid a \rangle = a_1^2 + a_2^2, \qquad \|a\| = \sqrt{a_1^2 + a_2^2}.
$$

A vector with $\|a\| = 1$ is **normalized**.

### Projection: the most quantum operation in this appendix

:::{attention} **The approximation problem**
Among all multiples $k{\color{#3d81f6} \vec b}$ of one vector, which is closest to ${\color{orange} \vec a}$?
:::

The answer defines the **orthogonal projection**. Choose $k$ so that the leftover **error vector** ${\color{#d81b60} \vec e} = {\color{orange} \vec a} - k{\color{#3d81f6} \vec b}$ is orthogonal to ${\color{#3d81f6} \vec b}$; any other choice leaves a longer error (Pythagoras). That choice gives:

:::{note} **Definition: Orthogonal projection**

$$
{\color{#004d40} \vec p} = \frac{{\color{orange} \vec a} \cdot {\color{#3d81f6} \vec b}}{{\color{#3d81f6} \vec b} \cdot {\color{#3d81f6} \vec b}} \; {\color{#3d81f6} \vec b},
$$

the shadow of ${\color{orange} \vec a}$ along ${\color{#3d81f6} \vec b}$.
:::

```{code-cell} python
:tags: [hide-input]

a_v = np.array([2.0, 3.0])
b_v = np.array([4.0, 1.0])
p_v = (a_v @ b_v) / (b_v @ b_v) * b_v

fig_pr, ax_pr = plt.subplots(figsize=(6.4, 4.6))
s = np.linspace(-0.5, 1.35, 2)
ax_pr.plot(s * b_v[0], s * b_v[1], color="0.85", lw=1.2, zorder=0)
for vec, color, label, dx, dy in [
    (a_v, "orange", r"$\vec a$", -0.25, 0.15),
    (b_v, "#3d81f6", r"$\vec b$", 0.1, -0.3),
    (p_v, "#004d40", r"$\vec p$", 0.05, 0.22),
]:
    ax_pr.annotate("", xy=vec, xytext=(0, 0),
                   arrowprops=dict(arrowstyle="->", color=color, lw=2.6))
    ax_pr.text(vec[0] + dx, vec[1] + dy, label, color=color, fontsize=14)
ax_pr.plot([p_v[0], a_v[0]], [p_v[1], a_v[1]], "--", color="#d81b60", lw=2.2)
ax_pr.text((p_v[0] + a_v[0]) / 2 + 0.12, (p_v[1] + a_v[1]) / 2, r"$\vec e$",
           color="#d81b60", fontsize=14)
u_hat = b_v / np.linalg.norm(b_v)
n_hat = np.array([-u_hat[1], u_hat[0]])
sq = 0.16
corner = p_v
ax_pr.plot([corner[0] - sq * u_hat[0], corner[0] - sq * u_hat[0] + sq * n_hat[0]],
           [corner[1] - sq * u_hat[1], corner[1] - sq * u_hat[1] + sq * n_hat[1]],
           color="0.4", lw=1)
ax_pr.plot([corner[0] - sq * u_hat[0] + sq * n_hat[0], corner[0] + sq * n_hat[0]],
           [corner[1] - sq * u_hat[1] + sq * n_hat[1], corner[1] + sq * n_hat[1]],
           color="0.4", lw=1)
ax_pr.set_xlim(-0.8, 5.2)
ax_pr.set_ylim(-0.8, 3.6)
ax_pr.set_aspect("equal")
ax_pr.grid(True, ls=":", alpha=0.5)
ax_pr.set_title("the projection p is the shadow of a along b; the error e is orthogonal", fontsize=10)
plt.show()
```

The picture contains a decomposition. Walking along ${\color{#004d40} \vec p}$ and then along ${\color{#d81b60} \vec e}$ lands exactly on ${\color{orange} \vec a}$:

$$
{\color{orange} \vec a} = \underbrace{{\color{#004d40} \vec p}}_{\text{parallel to } {\color{#3d81f6} \vec b}} + \underbrace{{\color{#d81b60} \vec e}}_{\text{orthogonal to } {\color{#3d81f6} \vec b}}.
$$

**Now the quantum payoff.** For an orthonormal basis $\{e_1, e_2, \ldots\}$ the projection formula collapses to $c_k = \langle e_k \mid a \rangle$, and expanding a vector in a basis is nothing but projecting it onto each basis direction in turn:

$$
\vec a = \sum_k c_k\, e_k, \qquad c_k = \langle e_k \mid a \rangle.
$$

In quantum mechanics the state $\psi$ is the vector, the eigenstates of a measurement are the orthonormal basis, and the numbers $|c_k|^2 = |\langle e_k \mid \psi \rangle|^2$ become the **probabilities of each outcome** (the Born rule). Every quantum measurement is, at its mathematical heart, the orthogonal projection drawn above.

:::{tip} **Activity: your first quantum normalization**

The vector $\vec{v} = (1, i)$ has complex components, like every quantum state. Compute its norm using the complex inner product $\langle v | v \rangle = \sum_k v_k^* v_k$, and write down the normalized vector.
:::

:::{seealso} Solution
:class: dropdown

$\langle v | v \rangle = 1^* \cdot 1 + i^* \cdot i = 1 + (-i)(i) = 1 + 1 = 2$, so $\|\vec v\| = \sqrt{2}$ and the normalized vector is $\tfrac{1}{\sqrt 2}(1, i)$. Forgetting the complex conjugate gives $1 + i^2 = 0$: a nonzero vector with zero length, which is the classic sign you dropped the star.
:::

## Matrices

### Linear systems as matrix equations

A system of linear equations is a matrix acting on a vector. The system

$$
\begin{aligned}
a_{11}x_1 + a_{12}x_2 &= b_1 \\
a_{21}x_1 + a_{22}x_2 &= b_2
\end{aligned}
$$

packs into a single matrix-vector product:

:::{important} **A linear system as a matrix equation**

$$
A\mathbf{x} = \mathbf{b}
$$

where $A$ holds the coefficients, $\mathbf{x}$ is the vector of unknowns, and $\mathbf{b}$ the right-hand side.
:::

Matrix times vector is the dot product of each row of $A$ with $\mathbf{x}$:

$$
A\mathbf{x} = \begin{pmatrix} a_{11}x_1 + a_{12}x_2 \\ a_{21}x_1 + a_{22}x_2 \end{pmatrix}.
$$

If $A$ is invertible, the solution is $\mathbf{x} = A^{-1}\mathbf{b}$.

```{code-cell} python
import numpy as np

A = np.array([[2, 3],
              [1, -2]])
b = np.array([7, 1])

# Solve by inversion, and with the recommended solver
x_inv = np.linalg.inv(A) @ b
x_solve = np.linalg.solve(A, b)

print("solution via inverse:", x_inv)
print("solution via solve  :", x_solve)
```

:::{tip} **Prefer `solve` over `inv`**
:class: dropdown

`np.linalg.solve(A, b)` is both faster and more numerically accurate than forming `np.linalg.inv(A) @ b`. Inverting a matrix explicitly is almost never necessary and should be avoided in real calculations; we show the inverse here only because it makes the algebra transparent.
:::

### Eigenvalues and eigenvectors

When a matrix acts on a vector it usually changes both its length and direction. Certain special vectors keep their direction and are only **rescaled**. These are **eigenvectors**, and the scaling factors are **eigenvalues**.

:::{important} **The eigenvalue problem**

A nonzero vector $\mathbf{v}$ is an eigenvector of $A$ if

$$
A\mathbf{v} = \lambda\mathbf{v},
$$

where the scalar $\lambda$ is its eigenvalue.
:::

Rearranging to $(A - \lambda I)\mathbf{v} = 0$, a nonzero solution exists only when the **characteristic equation** holds:

$$
\det(A - \lambda I) = 0.
$$

The sign and size of $\lambda$ say what happens to the eigenvector: $\lambda > 1$ stretches it, $0 < \lambda < 1$ compresses it, $\lambda < 0$ flips it, and $\lambda = 0$ collapses it. In quantum mechanics this exact structure reappears for **operators acting on wavefunctions**: eigenvalues are the measurable observables (energies, momenta) and eigenvectors are the states with definite outcomes. [Operators 1](../ch03/04-operators.md) makes that leap explicit, showing that a function is a vector with one component per point and that the Schrödinger equation $\hat H\psi = E\psi$ is this same eigenvalue problem $A\mathbf{v}=\lambda\mathbf{v}$.

```{code-cell} python
import numpy as np

A = np.array([[2, 1],
              [1, 2]])
vals, vecs = np.linalg.eig(A)

print("eigenvalues :", vals)
print("eigenvectors (columns):\n", vecs)

# Verify A v = lambda v for the first eigenpair
print("\nA @ v0        :", A @ vecs[:, 0])
print("lambda0 * v0  :", vals[0] * vecs[:, 0])
```


The whole story in one picture: a matrix turns almost every vector, but an eigenvector comes back parallel to itself.

```{code-cell} python
:tags: [hide-input]

A_eig = np.array([[2, 1], [1, 2]])
w = np.array([1.0, -0.35])
u = np.array([1.0, 1.0]) / np.sqrt(2)

fig_e, (axg, axe) = plt.subplots(1, 2, figsize=(9, 4.4))
for ax_, v1, v2, c1, c2, ttl in [
    (axg, w, A_eig @ w, "0.45", "steelblue", "a generic vector turns"),
    (axe, u, A_eig @ u, "0.45", "crimson", "an eigenvector only stretches"),
]:
    ax_.annotate("", xy=v1, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=c1, lw=2.5))
    ax_.annotate("", xy=v2, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=c2, lw=2.5))
    ax_.text(*(v1 * 1.15), r"$\vec{v}$", color=c1, fontsize=13)
    ax_.text(*(v2 * 1.06), r"$A\vec{v}$", color=c2, fontsize=13)
    ax_.set_xlim(-0.6, 3.0); ax_.set_ylim(-1.2, 2.6)
    ax_.set_aspect("equal"); ax_.grid(True, ls=":", alpha=0.6)
    ax_.set_title(ttl, fontsize=11)
fig_e.tight_layout()
plt.show()
```

On the left, $\vec v$ (gray) and $\color{steelblue} A\vec v$ (blue) point in different directions: the matrix rotated the vector. On the right, the eigenvector $\vec u = \tfrac{1}{\sqrt 2}(1,1)$ obeys $\color{crimson} A\vec u = 3\vec u$: same direction, three times longer. Eigenvectors are the directions along which a matrix acts like simple multiplication.

:::{tip} **Activity: eigenvalues of a spin operator**

The Pauli matrix $\sigma_x = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}$ represents a spin measurement along $x$. Find its eigenvalues and normalized eigenvectors by hand.
:::

:::{seealso} Solution
:class: dropdown

$\det(\sigma_x - \lambda I) = \lambda^2 - 1 = 0$ gives $\lambda = \pm 1$: the two possible outcomes of the measurement. For $\lambda = +1$: $\vec v_+ = \tfrac{1}{\sqrt 2}(1, 1)$; for $\lambda = -1$: $\vec v_- = \tfrac{1}{\sqrt 2}(1, -1)$. These are exactly the spin-right and spin-left states of [Chapter 5](../ch05/03-spin.md), and note they are orthogonal, as eigenvectors of distinct eigenvalues of a symmetric matrix must be.
:::

### The geometric action of a matrix

Different kinds of matrices deform a shape in characteristic ways:

| Matrix type | Example | Effect |
|---|---|---|
| Diagonal, unequal entries | `[[1.8, 0], [0, 0.8]]` | **Stretch**, different scaling per axis |
| Diagonal, equal entries | `[[0.7, 0], [0, 0.7]]` | **Uniform scaling** |
| Rotation (orthogonal) | `[[cosθ, -sinθ], [sinθ, cosθ]]` | **Rotation**, preserves lengths and angles |
| Off-diagonal term | `[[1, k], [0, 1]]` | **Shear**, slants without changing area |

We apply each matrix to the same small polygon to see how it transforms.

```{code-cell} python
:tags: [hide-input]
import numpy as np
import matplotlib.pyplot as plt

coords = np.array([[0, 0], [0.5, 0.5], [0.5, 1.5], [0, 1], [0, 0]]).T

stretch = np.array([[1.8, 0], [0, 0.8]])
rotation = np.array([[np.cos(np.pi / 6), -np.sin(np.pi / 6)],
                     [np.sin(np.pi / 6),  np.cos(np.pi / 6)]])
shear = np.array([[1, 0.8], [0, 1]])
scaling = np.array([[0.7, 0], [0, 0.7]])

transforms = {
    "Stretch (non-uniform)": stretch,
    "Rotation (30 deg)": rotation,
    "Shear": shear,
    "Scaling (uniform)": scaling,
}

fig, axes = plt.subplots(2, 2, figsize=(8, 8))
for ax, (name, M) in zip(axes.flat, transforms.items()):
    ax.plot(coords[0], coords[1], 'r--', label='original')
    new_coords = M @ coords
    ax.plot(new_coords[0], new_coords[1], 'b-', label='transformed')
    ax.set_title(name, fontsize=11)
    ax.set_aspect('equal', 'box')
    ax.set_xlim(-2, 2)
    ax.set_ylim(-1, 2)
    ax.grid(True, ls=':')
    ax.legend(fontsize=8, loc='upper left')

plt.suptitle('Fig.2 How different matrices deform the same shape', fontsize=13)
plt.tight_layout()
plt.show()
```

### A matrix in new axes: diagonalization

Turning the axes changes the *components* of a vector but not the vector, as in the tip on bases at the start of this page. A matrix is the same: its *entries* depend on the axes, while what it does to an arrow does not.

In the usual axes $\mathbf{e}_1 = (1, 0)$ and $\mathbf{e}_2 = (0, 1)$, the entry in row $m$ and column $n$ is a dot product, $A_{mn} = \mathbf{e}_m \cdot (A\mathbf{e}_n)$: the matrix turns $\mathbf{e}_n$ into $A\mathbf{e}_n$, and the entry says how much of that lands on $\mathbf{e}_m$. Turn to any two perpendicular unit vectors $\mathbf{u}_1$ and $\mathbf{u}_2$ and the same recipe gives the matrix in the new axes. In Dirac's notation it is a "sandwich" of a bra, the matrix and a ket:

$$
A'_{mn} = \mathbf{u}_m \cdot (A\mathbf{u}_n) = \langle \mathbf{u}_m \mid A \mid \mathbf{u}_n \rangle
$$

- The matrix has not changed: it turns and stretches every arrow exactly as before. Only its description changes.
- Read column $n$ of $A'$ as the arrow $A\mathbf{u}_n$ written in the new axes. The diagonal entry $A'_{nn}$ is the part of $A\mathbf{u}_n$ along its own axis; the off-diagonal entry is the part that lands on the other axis.

Try it: drag on the plane to turn the axes for $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$, the matrix of the eigenvalue picture above. The orange pieces are the off-diagonal entries. They shrink as you turn, and at $45^\circ$ they vanish: each $A\mathbf{u}_n$ then lies along its own axis. The trace and the determinant never change.

```{anywidget} ../widgets/matrix_arrows.mjs
{"mode": "axes"}
```

For this $A$, axes turned by an angle $\theta$, with $\mathbf{u}_1 = (\cos\theta, \sin\theta)$ and $\mathbf{u}_2 = (-\sin\theta, \cos\theta)$, give

$$
A'(\theta) = \begin{pmatrix} 2 + \sin 2\theta & \cos 2\theta \\ \cos 2\theta & 2 - \sin 2\theta \end{pmatrix}
$$

The off-diagonal entry $\cos 2\theta$ vanishes at $\theta = 45^\circ$. The trace is $4$ and the determinant is $4 - \sin^2 2\theta - \cos^2 2\theta = 3$ at every angle, so the eigenvalues, the roots of $\lambda^2 - 4\lambda + 3 = 0$, cannot change when the axes turn.

:::{note} **Example: diagonal in its own eigenbasis**
:class: dropdown

Write $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ in the axes of its eigenvectors, $\mathbf{u}_1 = \tfrac{1}{\sqrt{2}}(1, 1)$ and $\mathbf{u}_2 = \tfrac{1}{\sqrt{2}}(1, -1)$.

Each eigenvector is only stretched, $A\mathbf{u}_1 = 3\,\mathbf{u}_1$ and $A\mathbf{u}_2 = \mathbf{u}_2$, so every sandwich is an eigenvalue times an overlap, $\langle \mathbf{u}_m \mid A \mid \mathbf{u}_n \rangle = \lambda_n \langle \mathbf{u}_m \mid \mathbf{u}_n \rangle$. The axes are perpendicular unit vectors, so the overlap is 1 for $m = n$ and 0 otherwise:

$$
A' = \begin{pmatrix} 3\cdot 1 & 1\cdot 0 \\ 3\cdot 0 & 1\cdot 1 \end{pmatrix} = \begin{pmatrix} 3 & 0 \\ 0 & 1 \end{pmatrix}
$$

Check one entry by row times column: $A\mathbf{u}_1 = \tfrac{1}{\sqrt{2}}(3, 3)$, so $\langle \mathbf{u}_2 \mid A \mid \mathbf{u}_1 \rangle = \tfrac{1}{2}\big(1\cdot 3 + (-1)\cdot 3\big) = 0$. The trace is still $3 + 1 = 4$ and the determinant $3 \times 1 = 3$.

:::

:::{important} **A matrix is diagonal in the axes of its eigenvectors**

$$
\langle \mathbf{u}_m \mid A \mid \mathbf{u}_n \rangle = \lambda_n\,\delta_{mn}
$$

when the $\mathbf{u}_n$ are perpendicular unit eigenvectors, $A\mathbf{u}_n = \lambda_n\mathbf{u}_n$. The symbol $\delta_{mn}$ is 1 for $m = n$ and 0 otherwise, so the eigenvalues sit on the diagonal and everything else is zero.

:::

Finding those axes is called **diagonalizing** the matrix. A symmetric matrix always has perpendicular unit eigenvectors (so does a Hermitian one, see the next section), so it can always be diagonalized. In numpy, `eigh` returns the eigenvectors as the columns of a matrix `U`, and `U.T @ A @ U` computes every sandwich $\langle \mathbf{u}_m \mid A \mid \mathbf{u}_n \rangle$ at once: row $m$ of `U.T` is the bra, column $n$ of `U` the ket.

```{code-cell} python
import numpy as np

A_ax = np.array([[2.0, 1.0], [1.0, 2.0]])
lam_ax, U_ax = np.linalg.eigh(A_ax)              # columns of U_ax: the eigenvectors, the new axes
A_ax_new = U_ax.T @ A_ax @ U_ax                  # every sandwich at once

print("eigenvalues        :", lam_ax)            # eigh lists them in increasing order
print("A in the new axes  :\n", np.round(A_ax_new, 10) + 0.0)    # adding 0.0 prints -0. as 0.
print("trace before, after:", np.trace(A_ax), round(np.trace(A_ax_new), 10))
print("det   before, after:", round(np.linalg.det(A_ax), 10), round(np.linalg.det(A_ax_new), 10))
```

The new matrix is diagonal, with the eigenvalues $1$ and $3$ in increasing order, and the trace and determinant are unchanged. This is what "diagonalizing a Hamiltonian" means in [Operators 1](../ch03/04-operators.md): find the eigenvectors of $H$, write $H$ in those axes, and read the energies off the diagonal. For complex matrices the bra carries a complex conjugate, `U.conj().T @ A @ U`.

## Hermitian and unitary matrices

Out of all matrices, quantum mechanics leans on two families, distinguished by how they relate to their **conjugate transpose** $A^\dagger = (A^*)^{\mathsf T}$ (transpose, then complex-conjugate each entry).

### Hermitian matrices: real eigenvalues

:::{important} **Hermitian (self-adjoint) matrix**

$$
A^\dagger = A.
$$

For real matrices this is just **symmetric**, $A^{\mathsf T} = A$. Hermitian matrices have two properties that quantum mechanics depends on:

- all eigenvalues are **real**,
- eigenvectors for different eigenvalues are **orthogonal**.
:::

Because measured values are real, every observable (energy, position, momentum) is represented by a Hermitian operator. The reality of the eigenvalues is what guarantees a measurement returns a real number, and the orthogonality of eigenvectors is why distinct energy levels give orthogonal stationary states.

```{code-cell} python
import numpy as np

# A Hermitian matrix: A^dagger = A (note the i and -i off the diagonal)
A = np.array([[2.0, 1.0 - 1j],
              [1.0 + 1j, 3.0]])
print("Hermitian? A == A^dagger:", np.allclose(A, A.conj().T))

vals, vecs = np.linalg.eigh(A)
print("eigenvalues (all real):", vals)
# eigenvectors orthonormal: V^dagger V = I
print("eigenvectors orthonormal:", np.allclose(vecs.conj().T @ vecs, np.eye(2)))
```

### Unitary matrices: they preserve length

:::{important} **Unitary matrix**

$$
U^\dagger U = U U^\dagger = I, \qquad\text{so}\qquad U^{-1} = U^\dagger.
$$

A unitary matrix **preserves inner products and norms**: $\langle U\mathbf{x}\mid U\mathbf{y}\rangle = \langle\mathbf{x}\mid\mathbf{y}\rangle$. Its eigenvalues all have magnitude one, so they lie on the **unit circle** in the complex plane. For real matrices, unitary means **orthogonal**, a rotation or reflection.
:::

Because probability is the squared norm of the wavefunction, anything that must conserve probability is unitary: time evolution $e^{-i\hat H t/\hbar}$ and symmetry operations are all unitary. They rotate the state vector without changing its length.

```{code-cell} python
:tags: [hide-input]
import numpy as np
import matplotlib.pyplot as plt

theta = 0.7
U = np.array([[np.cos(theta), -np.sin(theta)],
              [np.sin(theta),  np.cos(theta)]])   # a rotation: real unitary

v = np.array([3.0, 4.0])
print("U preserves length:", np.linalg.norm(U @ v), "vs", np.linalg.norm(v))
print("U^dagger U = I:", np.allclose(U.conj().T @ U, np.eye(2)))

# Eigenvalues lie on the unit circle
eigvals = np.linalg.eigvals(U)
fig, ax = plt.subplots(figsize=(4.2, 4.2))
circle = np.exp(1j * np.linspace(0, 2 * np.pi, 200))
ax.plot(circle.real, circle.imag, 'k', lw=1)
ax.plot(eigvals.real, eigvals.imag, 'o', color='#d1495b', ms=10)
ax.axhline(0, color='gray', lw=0.5); ax.axvline(0, color='gray', lw=0.5)
ax.set_aspect('equal')
ax.set_xlabel('real'); ax.set_ylabel('imaginary')
ax.set_title('Fig.3 Unitary eigenvalues sit on the unit circle')
plt.tight_layout()
plt.show()
```

Hermitian and unitary matrices are two sides of one coin: if $\hat H$ is Hermitian, then $e^{-i\hat H t/\hbar}$ is unitary. Real observables generate probability-conserving evolution. [Operators 2](../ch03/05-hermitian-operators-and-commutators.md) proves the two Hermitian properties, and [Time dependence](../ch03/07-time-dependence.md) uses the unitary one.

## Operators on a two-dimensional grid

[Operators 1](../ch03/04-operators.md) samples a function on a grid and turns $d^2/dx^2$ into the tridiagonal matrix $D_2$, with the row pattern $(1, -2, 1)/\Delta x^2$. Nothing about that idea is special to one dimension. On a 2D grid, the natural second-derivative operator is the **Laplacian** $\nabla^2 = \partial_x^2 + \partial_y^2$, whose continuous meaning is explored in [div, grad, curl](04-div-grad-curl.md). Discretized, it becomes the **five-point pattern**: the center point with weight $-4$ and its four nearest neighbors with weight $+1$.

To store a 2D grid of values as a single vector, we flatten it row by row. The Laplacian is then still a matrix, now with a **block-banded** sparsity pattern: the horizontal neighbors sit on the near diagonals, and the vertical neighbors appear as off-diagonal blocks one grid-row away.

```{code-cell} python
:tags: [hide-input]
import numpy as np
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))

# Panel a: 2D grid with the five-point stencil highlighted
m = 5
for i in range(m):
    for j in range(m):
        axes[0].plot(i, j, 'o', color='0.82', ms=13)
cx, cy = 2, 2
for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
    axes[0].annotate('', xy=(cx + dx, cy + dy), xytext=(cx, cy),
                     arrowprops=dict(arrowstyle='->', color='#d1495b', lw=1.5))
    axes[0].plot(cx + dx, cy + dy, 'o', color='#d1495b', ms=15)
    axes[0].text(cx + dx, cy + dy + 0.22, '+1', ha='center', color='#d1495b', fontsize=10)
axes[0].plot(cx, cy, 'o', color='#2e4057', ms=17)
axes[0].text(cx, cy + 0.24, '-4', ha='center', color='white', fontsize=9, fontweight='bold')
axes[0].set_xlim(-0.6, 4.6); axes[0].set_ylim(-0.6, 4.6)
axes[0].set_aspect('equal'); axes[0].axis('off')
axes[0].set_title('Fig.4a The five-point pattern of the 2D Laplacian')

# Panel b: sparsity of the 2D Laplacian, built by a Kronecker sum
n = 6
lap1d = -2 * np.eye(n) + np.eye(n, k=1) + np.eye(n, k=-1)
eye = np.eye(n)
lap2d = np.kron(lap1d, eye) + np.kron(eye, lap1d)   # (n^2) x (n^2)
axes[1].spy(lap2d, markersize=4, color='#2e4057')
axes[1].set_title(f'Fig.4b 2D Laplacian on a {n}x{n} grid ({n*n}x{n*n} matrix)')
axes[1].set_xlabel('column'); axes[1].set_ylabel('row')

plt.tight_layout()
plt.show()
```

The `np.kron` (Kronecker product) construction is the standard way to assemble multidimensional operators from 1D pieces: $\nabla^2 = D_2 \otimes I + I \otimes D_2$. The same trick builds 3D operators for real atoms and molecules. The matrix grows fast ($N^2 \times N^2$ for an $N\times N$ grid), but it stays overwhelmingly sparse, which is what makes large quantum calculations feasible.

## Problems

### Problem 1: Dot product and angle

Find $\langle a \mid b \rangle$ and the angle between $a = (1, 2)$ and $b = (3, -1)$.

:::{admonition} **Solution**
:class: dropdown solution

$$
\langle a \mid b \rangle = (1)(3) + (2)(-1) = 1.
$$

With $|a| = \sqrt{5}$ and $|b| = \sqrt{10}$,

$$
\cos\theta = \frac{1}{\sqrt{5}\sqrt{10}} = \frac{1}{\sqrt{50}} \approx 0.141,
\qquad \theta \approx 81.9^\circ.
$$
:::

### Problem 2: Normalize a vector

Normalize $v = (3, 4)$.

:::{admonition} **Solution**
:class: dropdown solution

$|v| = \sqrt{9 + 16} = 5$, so the normalized vector is $\hat{v} = (3/5,\ 4/5)$, which has length $1$.
:::

### Problem 3: Check orthogonality

Are $(1, 1)$ and $(1, -1)$ orthogonal? Are they orthonormal?

:::{admonition} **Solution**
:class: dropdown solution

Their dot product is $(1)(1) + (1)(-1) = 0$, so they are orthogonal. Each has length $\sqrt{2}$, not $1$, so they are orthogonal but **not** orthonormal. Dividing each by $\sqrt{2}$ makes them orthonormal.
:::

### Problem 4: Eigenvalues by hand

Find the eigenvalues of $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$.

:::{admonition} **Solution**
:class: dropdown solution

$$
\det(A - \lambda I) = (2 - \lambda)^2 - 1 = 0 \;\Rightarrow\; (2-\lambda) = \pm 1,
$$

so $\lambda = 3$ and $\lambda = 1$, matching the numerical output above.
:::

### Problem 5: Solve a linear system

Solve $\begin{pmatrix} 2 & 3 \\ 1 & -2 \end{pmatrix}\mathbf{x} = \begin{pmatrix} 7 \\ 1 \end{pmatrix}$ by hand and check against the code.

### Problem 6: Rotation preserves length

Show that the rotation matrix $R = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$ leaves the norm of any vector unchanged.

### Problem 7: Eigenvector direction

Verify that $(1, 1)$ is an eigenvector of $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ and identify its eigenvalue.

### Problem 8: Complex inner product

For complex vectors the inner product conjugates the first entry: $\langle a \mid b \rangle = \sum_i a_i^* b_i$. Compute $\langle a \mid a \rangle$ for $a = (1,\ i)$ and confirm it is real and positive.

### Problem 9: Is it Hermitian?

Decide whether $A = \begin{pmatrix} 1 & 2i \\ -2i & 3 \end{pmatrix}$ is Hermitian, and predict whether its eigenvalues are real.

:::{admonition} **Solution**
:class: dropdown solution

The conjugate transpose swaps the off-diagonal entries and conjugates them: $(2i)^* = -2i$ moves to the lower left, which already holds $-2i$. So $A^\dagger = A$: the matrix is Hermitian, and its eigenvalues must be real.
:::

### Problem 10: Hermitian generates unitary

Explain in one or two sentences why, if $\hat H$ is Hermitian, the time-evolution operator $e^{-i\hat H t/\hbar}$ is unitary and therefore conserves probability.
