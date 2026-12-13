---
kernelspec:
  name: python3
  display_name: Python 3
---

# Python Basics

[![Open in Colab](../assets/colab-badge.svg)](https://colab.research.google.com/github/DPotoyan/Chem324/blob/master/notebooks/appendix-python-basics.ipynb)


:::{note} **What this page covers**

- The handful of Python ideas that every lab and project in this course uses: numbers, lists, loops, conditions and functions.
- If you already know Python, skim the code cells and go straight to [NumPy](02-numpy.md).
- Open the page in Colab with the badge above to edit and run every cell.
:::

Python reads almost like plain English, and a few lines go a long way. Here is a loop over a list of molecules with a condition inside:

```{code-cell} python
molecules = ["H2O", "CH4", "NH3", "XeF4", "C2H4", "NaCl"]

for item in molecules:
    if item == "NaCl":
        print(item, "is a salt")
    else:
        print(item, "is a molecule")
```

The rest of this page explains each piece of that example.

## Comments and indentation

A **comment** starts with `#` and is ignored by Python. Use comments to say what a line is for.

```{code-cell} python
# A comment can sit on its own line
print("Hi")
print("World")  # or at the end of a line
```

**Indentation** is part of the language. Lines that belong to a loop, a condition or a function are indented by four spaces, and a line indented for no reason is an error:

```{code-cell} python
:tags: [raises-exception]

print("Hello")     # not indented: fine
    print("World") # indented for no reason: Python stops here
```

## Numbers

Python has integers (`2`), floats (`3.14`) and complex numbers (`1.2 + 2.5j`).

```{code-cell} python
x = 3            # a variable called x
print(x + 18)    # addition
print(x - 1)     # subtraction
print(x * 2)     # multiplication
print(x / 2)     # division
print(x ** 2)    # power
```

In a notebook the value of the last line of a cell is displayed without `print`:

```{code-cell} python
x, y, z = 1, 2.5, 5    # several assignments on one line
x + y, x * z, type(y)
```

Complex numbers are built in, with `j` for the imaginary unit. Quantum mechanics uses them constantly ([Appendix A.2](../math/02-trigonometry-and-complex-numbers.md)).

```{code-cell} python
z1 = 10 + 2j
z1.real, z1.imag, z1.conjugate(), abs(z1)
```

## True and false

Comparisons return the **Booleans** `True` or `False`. The operators are `==` (equal), `!=` (not equal), `>`, `<`, `>=` and `<=`, and they combine with `and`, `or` and `not`.

```{code-cell} python
y = 2.3
y > 2, y == 2.3, y != 2.3, (y > 2) and (y < 3)
```

## Strings

Text goes in single or double quotes. An **f-string** inserts values into text, with an optional format after a colon.

```{code-cell} python
element = "Helium"
mass = 4.002602
symbol = element[:2]                    # the first two letters
f"{element} ({symbol}) has mass {mass:.2f} u"
```

## Lists

A **list** holds any sequence of items in order.

![A list drawn as a row of numbered boxes](images/list.png)

```{code-cell} python
xs = [3, 1, 2, 5, 6]
xs.append(145)           # add an item at the end
xs[2] = 10               # change an item
print(xs)
print(len(xs), min(xs), max(xs), 5 in xs)
```

### Indexing and slicing

Counting starts at **zero**. `a[i]` is item `i`, negative indices count from the end, and the slice `a[i:j]` runs from item `i` up to but not including item `j`.

![A slice picks out a run of boxes from a list](images/list_slice.png)

```{code-cell} python
nums = list(range(0, 30, 3))    # from 0 up to (not including) 30 in steps of 3
print(nums)
print(nums[0], nums[-1])        # first and last
print(nums[2:5])                # items 2, 3, 4
print(nums[::2])                # every second item
```

### Loops

A `for` loop repeats the indented block once for each item. `range(n)` supplies the integers 0 to n - 1.

```{code-cell} python
for n in range(1, 5):
    print(n, n**2)
```

A common pattern builds a new list from an old one:

```{code-cell} python
squares = []
for n in range(6):
    squares.append(n**2)
squares
```

A **list comprehension** does the same in one line, and can filter with a condition:

```{code-cell} python
squares = [n**2 for n in range(6)]
even_squares = [n**2 for n in range(6) if n % 2 == 0]
squares, even_squares
```

## Conditions

`if`, `elif` and `else` choose which block runs.

```{code-cell} python
x = 9

if x < 9:
    print("x is less than 9")
elif x == 9:
    print("x equals 9")
else:
    print("x is greater than 9")
```

A `while` loop repeats as long as its condition holds. Here it counts how many half-lives it takes for 500 g of a radioactive sample to fall below 10 g:

```{code-cell} python
mass = 500.0
half_lives = 0

while mass > 10.0:
    mass = mass / 2
    half_lives = half_lives + 1

print(half_lives, "half-lives leave", mass, "g")
```

## Dictionaries

A **dictionary** stores values under names (keys) instead of positions.

```{code-cell} python
masses = {"H": 1.008, "He": 4.003, "Li": 6.94}
masses["C"] = 12.011          # add an entry
print(masses["He"])           # look one up

for symbol, m in masses.items():
    print(symbol, m)
```

## Functions

A **function** packages a calculation under a name. Define it with `def`, list its inputs, and hand back the result with `return`. The text in triple quotes documents what it expects.

```{code-cell} python
def kinetic_energy(m, v):
    """Kinetic energy in joules, for a mass m in kg and a speed v in m/s."""
    return 0.5 * m * v**2

kinetic_energy(9.109e-31, 2.19e6)   # an electron at the speed of Bohr's first orbit
```

Inputs can have **default values**. Such an input can be left out, or set by name:

```{code-cell} python
def spring_energy(x, k=1.0, x0=0.0):
    """Potential energy of a spring with force constant k and rest position x0."""
    return 0.5 * k * (x - x0)**2

print(spring_energy(2))
print(spring_energy(2, k=10))
print(spring_energy(2, k=10, x0=0.5))
```

Functions from libraries are used the same way after an `import`. The next page is about the most important library, [NumPy](02-numpy.md).

```{code-cell} python
import numpy as np

np.sqrt(2), np.exp(1), np.pi
```

## Exercises

**1. True or false.** Predict each result, then check it.

```python
1. 1 < 2 and 4 > 2
2. not (1 < 2 or 4 > 2)
3. 3 == 3.0
4. "H" in ["H", "He", "Li"]
```

**2. Slicing.** Slice the string `s = "seehemewe"` to produce `"see"`, `"he"`, `"me"`, `"we"` and `"hem"`.

**3. Lists.** Create `x = [1, 2, 4, "dog", "xy"]` and `y = [3, 4, 5, "cat", "a"]`. What do `x + y` and `x[:3] + y[:3]` give, and why?

**4. Strings as formulas.** Start from `mol1 = "CH3"` and `mol2 = "CH2"`. Using only `+` and `*` on these two strings, build the formula of octane, `"CH3CH2CH2CH2CH2CH2CH2CH3"`.

**5. A polynomial.** Write a function for $y = ax^n + bx^3 + c$ with defaults $n = 1$, $a = b = 1$, $c = -6$, and evaluate it at $x = -2$, $0$ and $2.1$.

**6. A rate law.** Complete the function below for the rate of a reaction $n\mathrm{A} \to \mathrm{P}$, rate $= k[\mathrm{A}]^n$.

```python
def rate(A0, k=1.0, n=1):
    """Rate in M/s for a concentration A0 in M, rate constant k and order n."""
```

**7. The ideal gas law.** Write a function, with a docstring, that returns the pressure of an ideal gas from its volume, temperature and amount ($R = 0.08206$ L atm/mol K). Call it once with the inputs in order and once with every input given by name.

**8. Hydrocarbon mass.** Write a function that takes the numbers of carbon and hydrogen atoms in a hydrocarbon and returns its molar mass and the fraction of the mass that is carbon.

**9. Radioactive decay.** Carbon-14 has a half-life of 5730 years. Using a `while` loop, find how many half-lives, and how many years, it takes for 500.0 g to fall below 10.00 g.

**10. Distances between atoms.** The code below places five atoms at random points in space. Find the distance between each pair of atoms and print the shortest one.

```python
from random import randint

atoms = []
for a in range(5):
    x, y, z = randint(0, 20), randint(0, 20), randint(0, 20)
    atoms.append((x, y, z))
```
