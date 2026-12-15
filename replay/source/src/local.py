"""Rational logarithm intervals and local coefficients for the curve E_0.

All logarithms used in a bound have rational endpoints.  A local coefficient
is an exact Fraction until a caller chooses to round it down on the UNIT grid.
The parameters follow the manuscript: l is the auxiliary prime, p the prime
at which the coefficient is evaluated, and v the candidate power valuation.
"""
from fractions import Fraction as Q
from functools import cache
from math import ceil, floor, gcd, isqrt

UNIT = 100_000
LOG = 1_000_000
AUX = [11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]


def primes(limit):
    return [p for p in range(2, limit + 1)
            if all(p % d for d in range(2, isqrt(p) + 1))]


@cache
def divisors(n):
    small = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return tuple(sorted(set(small) | {n // d for d in small}))


def log_series(x):
    """Enclose log(x) on [1,2] by the first 12 terms of the atanh series."""
    x = Q(x)
    if not 1 <= x <= 2:
        raise ValueError("The logarithm series requires 1 <= x <= 2")
    u = (x - 1) / (x + 1)
    lower = 2 * sum(u**j / j for j in range(1, 24, 2))
    remainder = 2 * u**25 / (25 * (1 - u*u))
    return lower, lower + remainder


@cache
def log_bounds(x):
    x = Q(x)
    if x < 1:
        raise ValueError("The height certificates require logarithm arguments >= 1")
    exponent = 0
    while x >= 2:
        x /= 2
        exponent += 1
    lower, upper = log_series(x)
    two_lower, two_upper = log_series(2)
    return (Q(floor(LOG * (lower + exponent * two_lower)), LOG),
            Q(ceil(LOG * (upper + exponent * two_upper)), LOG))


def lo(x):
    return log_bounds(x)[0]


def hi(x):
    return log_bounds(x)[1]


def positive_weight_upper(coefficient, p):
    return coefficient * (hi(p) if coefficient >= 0 else lo(p))


@cache
def local_numerators(p, e):
    """Return the numerators of a_p(e), b_p(e), d*_p(e) over e."""
    i = 0
    while (p - 1) * p**i < e:
        i += 1
    quotient, valuation = e, 0
    while quotient % p == 0:
        quotient //= p
        valuation += 1
    return e // (p - 1) + 1, i * e - p**i, e - 1 + valuation * e


def D(l):
    return l*l + l - 12


def R(l):
    return Q(l * (l + 5), D(l))


@cache
def shifted_cost(l, p, e, residue):
    """The term subtracted from m_p, evaluated with the ceiling shift mod 2l."""
    a, b, different = local_numerators(p, e)
    count = (l - 1) // 2
    denominator = 2 * l * e
    total = 0
    for j in range(1, count + 1):
        top = max(j * different + (j + 1) * a,
                  (j + 1) * (1 + int(p == 2)) * e)
        shift = j * j * residue % (2 * l)
        ceiling = -((e * shift - 2 * l * top) // denominator)
        total += (ceiling * e + (j + 1) * b) * (2 * l) + shift * e
    return Q(12 * total, D(l) * e * count)


@cache
def kernel(l, p, e, dmax, w):
    """Half the local ceiling cost for an even multiplicity, with w = m/2 mod l."""
    a, b, d = local_numerators(p, e)
    d = min(d, dmax * e)
    count = (l - 1) // 2
    total = 0
    for j in range(1, count + 1):
        top = max(j*d + (j+1)*a, (j+1) * (2 if p == 2 else 1) * e)
        shift = (j*j*w) % l
        rounded = -((shift*e - top*l) // (e*l))
        total += (rounded*e + (j+1)*b) * l + shift*e
    return Q(12 * total, D(l) * count * e)


@cache
def kscore(l, p, v, mode):
    """Normalized E_0 score f_l(p,v) for the 2-torsion or mu_6 data."""
    if mode not in (2, 6):
        raise ValueError(f"Unknown E_0 data: {mode}")
    e0 = 1 if mode == 2 else 3
    half_valuation = max(0, v - 4) if p == 2 else v
    selected = half_valuation
    if p == l or (mode == 2 and p == 2) or half_valuation % l == 0:
        selected = 0

    if p == 2:
        if v >= 5:
            indices = [2*e0*l // gcd(half_valuation, e0*l)]
            different_cap = 2
        elif v == 4:
            indices, different_cap = [2], 1
        else:
            indices = [e for e in divisors(48) if e % 2 == 0]
            different_cap = 5
    elif p == 3 and mode == 6:
        different_cap = 2
        if v == 0:
            indices = [2, 6, 8]
        elif v % l == 0:
            indices = [2, 6]
        else:
            indices = [2, 6, 2*l, 6*l]
    elif p == l:
        different_cap = 2
        if v == 0:
            indices = [l-1, l*(l-1), l*l-1]
        else:
            factors = [1, l] if e0 == 1 or l % 3 == 1 else [1, 3, l, 3*l]
            indices = [(l-1) * factor for factor in factors]
    else:
        indices = [e0*l // gcd(v, e0*l)]
        different_cap = 1

    return selected - max(kernel(l, p, e, different_cap, selected % l)
                          for e in indices)


PRIMES = primes(167)
