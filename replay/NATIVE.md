# The residue sieve in Computation 4.1

Run the following from `replay/` with Python 3.10 or later, NumPy and a C++17 compiler.

```sh
python -B check_native.py
```

The script compiles [sieve.cpp](sieve.cpp) in a fresh temporary directory and loads it through [engine.py](engine.py). The fixture uses Python’s `random.Random(20261216)`. The comparisons check every index of 80 small synthetic blocks. They evaluate the complementary integer directly and compare its reductions with explicit sets of fourth or fifth powers, including zero. The tests also cover 72 planted endpoints, bisection, a 64-bit length with an immediately empty residue table, and the handling of invalid input. The planted identities use exponent one so that the desired signs and endpoint positions can be prescribed exactly. These tests do not repeat the five searches in Section 4.

## From a progression to allowed indices

On the first axis the test is whether $z^p-x^4$ is a fifth power modulo each modulus. On the other axis the test is whether $z^p-y^5$ is a fourth power, where $y=2^b t$. The function `data` includes the block offset in the first term and multiplies both the first term and the step by $2^b$ when the variable is $t$. All these operations take place in Python integers before reduction.

For a target degree $d$, the moduli are 64 and the primes $q<360$ congruent to 1 modulo $d$. There are 34 such primes for $d=4$ and 17 for $d=5$, within the limit of 35 in `moduli`. The moduli are pairwise coprime. Each table in `sieve` marks exactly those index residues that pass that test. An empty table rules out the block, and a full table imposes no condition.

Suppose the current modulus is $m$, with accepted representatives $0\le u<m$. Adjoining a fresh modulus $q$ examines every lift $u+mk$, $0\le k<q$. Each lift is visited once. The two groups built in this manner have coprime moduli $m,n$ and sets of accepted representatives $A,B$. Tests that were not merged are applied individually at the end.

For $u\in A$ with $u<N$, write
$$
i=u+mj,\qquad 0\le j<1+\left\lfloor\frac{N-1-u}{m}\right\rfloor .
$$
For $n>1$ put $h=um^{-1}\bmod n$ and replace each $v\in B$ by $v'=vm^{-1}\bmod n$. The possible values of $j$ are exactly
$$
j=v'-h+kn,\qquad k\ge 0,
$$
intersected with the preceding interval. Negative $k$ cannot contribute since $0\le v',h<n$. The call to `lower_bound` removes the negative values in the first pass. For $n=1$ the program sets $v'=h=0$ and simply visits every admissible $j$. Thus the two grouped tests enumerate each candidate index once.

## Bounds and failure handling

The two group moduli never exceed $20{,}000{,}000$. The program uses a signed 64-bit integer for their products, the inverse calculation, block lengths and indices. The products of two residues or moduli are at most $4\cdot 10^{14}$. In the Euclidean algorithm the absolute coefficients are bounded by the larger initial operand. Individual table moduli are below 400, so their residue products fit in a 32-bit integer. The floating-point scores affect only the order and grouping of tests.

The native routine returns $-1$ when the result buffer is too small. In that case `survivors` discards the partial buffer and processes both disjoint halves with their own offsets. Other negative returns raise an exception. The caller checks every returned index against its block length. The function `do` uses direct enumeration for blocks of length at most 30. Each candidate is checked by [jobs.exact](jobs.py) using integer arithmetic.
