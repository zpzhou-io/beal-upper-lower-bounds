"""Exact checks for the Hilbert symbol argument over the octic field.

Run with Python 3.10 or later. Coefficients always start with the constant.
Standard library only. Use python -B paper/check_octic.py without -O.
This checks arithmetic for Appendix A. It does not classify octic fields.
"""

from fractions import Fraction
from math import comb, prod

H = (-940, -480, 840, 560, -140, -168, -28, 4, 1)
D = len(H) - 1
ONE = (1,) + (0,) * (D - 1)
DELTA = tuple(Fraction(c, 410) for c in
              (-433760, -310800, 162730, 203740, 57915, 1471, -1706, -231))
U = (1, Fraction(1, 2), 0, 3, 1, Fraction(1, 4), 0, 0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def multiply(a, b):
    """Multiply two representatives and reduce by the monic polynomial h."""
    c = [0] * (2 * D - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            c[i+j] += u * v
    for i in range(2 * D - 2, D - 1, -1):
        for j in range(D):
            c[i-D+j] -= c[i] * H[j]
    return tuple(c[:D])


def trace(a):
    """Take the diagonal sum of multiplication by a in the power basis."""
    basis = [(0,) * i + (1,) + (0,) * (D-1-i) for i in range(D)]
    return sum(multiply(a, e)[i] for i, e in enumerate(basis))


def integral_charpoly(a):
    """Newton identities applied to the traces of a, ..., a^8."""
    power = ONE
    traces = [0]
    descending = [1]
    for k in range(1, D + 1):
        power = multiply(power, a)
        traces.append(trace(power))
        total = sum(descending[k-i] * traces[i] for i in range(1, k+1))
        coefficient = -Fraction(total, k)
        require(coefficient.denominator == 1, 'Nonintegral coefficient')
        descending.append(int(coefficient))
    return tuple(reversed(descending))


def check_field():
    c = integral_charpoly(DELTA)
    require(c == (16075451281734009, 1674614305784376, 131025067599636,
                  4388013600264, 76379886450, -653951424, 1781444, -2256, 1),
            'Transcription of P')
    quotient = tuple(Fraction(u-v, 8) for u, v in zip(DELTA, multiply(U, U)))
    b = integral_charpoly(quotient)
    require(b[0] == 73310444181724404270, 'Unexpected norm for the quotient')
    require(c[0] == 3**6 * 11**4 * 197**4, 'Unexpected norm for delta')
    require(c[1] % 11 == 0 and c[1] % 121 != 0, 'Expected v_11(c_1) = 1')

    # At t >= 0 the terms of P(-t) of degrees 5 through 8 are nonnegative.
    # The rest is t^2 (c4 t^2 - c3 t + c2/2) + (c2 t^2/2 - c1 t + c0).
    require(all((-1)**i * c[i] >= 0 for i in range(5, D+1)), 'Leading signs')
    require(c[4] > 0 and c[2] > 0 and c[3]**2 < 2*c[4]*c[2]
            and c[1]**2 < 2*c[2]*c[0], 'Quadratic positivity')

    # Modulo 5 check (t-1)^7(t+1). Modulo 7 check (t-2)^8.
    v = [(-1)**(7-i) * comb(7, i) for i in range(8)]
    p5 = [a+b for a, b in zip(v + [0], [0] + v)]
    p7 = [(-2)**(8-i) * comb(8, i) for i in range(9)]
    for p, target in ((5, p5), (7, p7)):
        require(all((a-b) % p == 0 for a, b in zip(c, target)),
                f'Characteristic polynomial mismatch modulo {p}')
    print('Characteristic polynomials in ascending order')
    print('delta', c)
    print('(delta - u^2)/8', b)
    print('PASS  Integrality, positivity, norm, valuation and reductions')


DNUM = [-433760, -310800, 162730, 203740, 57915, 1471, -1706, -231]  # 410 delta
G = [-1, 2, 2, 4, 10]
PSI = [14, 14, 20, 25]


def value(f, x, q):
    return sum(a * x**i for i, a in enumerate(f)) % q


def trim(f, q):
    r = [a % q for a in f]
    while r and not r[-1]:
        r.pop()
    return r


def rem(f, g, q):
    f = trim(f, q)
    inv = pow(g[-1], -1, q)
    while len(f) >= len(g):
        c = f[-1] * inv
        for i, a in enumerate(g):
            f[i - len(g)] -= c * a
        f = trim(f, q)
    return f


def gcd(f, g, q):
    f, g = trim(f, q), trim(g, q)
    while g:
        f, g = g, rem(f, g, q)
    return f


def degrees(f, q):
    """gcd(f, T^(q^d) - T) collects all distinct factors of degree dividing d."""
    f = trim(f, q)
    u, result = [0, 1], []
    for d in range(1, len(f)):
        # Raise u to q by substituting T^q for T over F_q.
        powers = [0] * (q * len(u) + 2)
        powers[:q * len(u):q] = u
        u = rem(powers, f, q)
        powers[1] -= 1
        n = len(gcd(f, powers, q)) - 1 - sum(e for e in result if d % e == 0)
        assert n >= 0 and n % d == 0
        result.extend([d] * (n // d))
        if sum(result) == len(f) - 1:
            return tuple(result)
    raise ValueError("Repeated factor or constant polynomial")


def fibre(eta):
    return [eta, -4 * eta, 0, 0, 0, 56, 56, 80, 100]


def check_residues():
    if not __debug__:
        raise SystemExit("Run without -O.")
    assert degrees(H, 17) == (8,)
    # q, degrees of H, gcd(H,D), PSI, G, and possible nondegenerate residues
    rows = [
        (3, (1, 1, 6), (6,), (3,), (4,), []),
        (11, (1, 1, 2, 4), (1, 1), (3,), (1, 3), [7]),
        (197, (1, 1, 1, 1, 2, 2), (2, 2), (1, 2), (1, 3), [177]),
    ]
    for q, h, selected, psi, g, expected in rows:
        assert degrees(H, q) == h and degrees(gcd(H, DNUM, q), q) == selected
        assert degrees(PSI, q) == psi and degrees(G, q) == g
        counts = [sum(value(fibre(a), t, q) == 0 for t in range(q)) for a in range(2, q)]
        histogram = {3: [0, 1, 0, 0, 0], 11: [4, 3, 1, 1, 0], 197: [72, 70, 37, 15, 1]}
        assert [counts.count(i) for i in range(5)] == histogram[q]
        linear = [a for a, n in enumerate(counts, 2) if n == h.count(1)]
        # Also check by the one-pass parameter count in the appendix.
        tally = [0] * q
        for r in range(q):
            if (4*r-1) % q:
                a = (4 * r**5 * value(PSI, r, q) * pow(4*r-1, -1, q)) % q
                tally[a] += 1
        assert counts == tally[2:]
        assert linear == expected and all(degrees(fibre(a), q) == h for a in linear)
        print(q, "degrees", h, "selected", selected, "eta", linear)

    # The two 11-adic roots lift uniquely. D vanishes to orders 1 and 3.
    assert [(t, value(DNUM, t, 121)) for t in range(121) if not value(H, t, 121)] == [(59, 0), (93, 44)]
    orders = []
    for t in [4, 5]:
        for m in [11, 121, 1331]:
            t, = [a for a in range(t, 11*m, m) if value(H, a, 11*m) == 0]
        orders.append(next(i for i in range(4) if value(DNUM, t, 11**(i+1))))
    assert sorted(orders) == [1, 3]

    assert all(value(fibre(7), t, 11) == 0 for t in [-1, -2])
    assert [value(G, t, 11) for t in [-1, -2]] == [5, 10]
    assert pow(prod(value(G, t, 11) for t in [-1, -2]), 5, 11) == 10
    norms = []
    for f in [[20, -86, 1], [-2, -81, 1]]:
        assert degrees(f, 197) == (2,) and not rem(fibre(177), f, 197)
        a, b = rem(G, f, 197)
        norms.append((a*a - f[1]*a*b + f[0]*b*b) % 197)
    assert norms == [62, 116] and all(pow(n, 98, 197) == 1 for n in norms)
    print("PASS local checks. Character products at 11 and 197 are -1 and +1.")



def determinant(rows):
    """Fraction-free elimination with row swaps, including singular inputs."""
    n, sign, last = len(rows), 1, 1
    for i in range(n - 1):
        j = next((k for k in range(i, n) if rows[k][i]), None)
        if j is None:
            return 0
        if j != i:
            rows[j], rows[i] = rows[i], rows[j]
            sign *= -1
        for r in range(i+1, n):
            for k in range(i+1, n):
                a = rows[r][k] * rows[i][i] - rows[i][k] * rows[r][i]
                rows[r][k], rem0 = divmod(a, last)
                assert rem0 == 0
        last = rows[i][i]
    return sign * rows[-1][-1]


def disc(f):
    """Compute the discriminant by the Sylvester determinant."""
    n = len(f)-1
    der = [i*f[i] for i in range(1, n+1)]
    rows = []
    for v, k in [(f, n-1), (der, n)]:
        for j in range(k):
            rows.append([0]*j + v[::-1] + [0]*(k-1-j))
    res = determinant(rows) * (-1)**(n*(n-1)//2)
    assert res % f[-1] == 0
    return res // f[-1]


def check_identities():
    assert disc(G) == -(2**6 * 5**2 * 7**3)
    assert disc(PSI) == -(2**2 * 5**7 * 7)
    # The Sylvester matrix has size 15 and affine entries in t.
    # Its determinant has degree <= 15, so 16 values prove the identity.
    for t in range(16):
        f = fibre(t)
        assert disc(f) == -(2**28 * 5**12 * 7**7) * t**4 * (t-1)**4
        assert f == [t, -4*t, 0, 0, 0] + [4*c for c in PSI]
        # Both identities have degree at most eight in x.
        for x in range(9):
            a = sum(c*x**i for i,c in enumerate(f))
            b = sum(i*f[i]*x**(i-1) for i in range(1,9))
            g = sum(c*x**i for i,c in enumerate(G))
            assert a == g*g + (1-t)*(4*x-1)
            assert (4*x-1)*b - 4*a == 280*x**4*g
    assert sum(c*Fraction(1,4)**i for i,c in enumerate(G)) == Fraction(-35,128)
    for q, n, order in [(197, 5, 4), (197, 7, 1), (11, 7, 3), (3, 7, 6)]:
        assert next(i for i in range(1, n+1) if pow(q, i, n) == 1) == order
    print("PASS  Polynomial identities, discriminants, and multiplicative orders")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    check_identities()
    check_field()
    check_residues()
