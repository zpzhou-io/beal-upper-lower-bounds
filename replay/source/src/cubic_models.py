"""Exact local costs for the two orientations of the cubic auxiliary curve."""

from functools import cache
from math import floor, gcd

from src.local import UNIT, divisors, shifted_cost


@cache
def _score(l, p, valuation, multiplicity, two_torsion):
    v = multiplicity * valuation
    if p == 3:
        v = max(0, v - 3 * multiplicity)
    selected = v if p != l and v % l and (p != 2 or not two_torsion) else 0
    level = 4 if two_torsion else 12
    if p in (2, 3):
        if two_torsion:
            multiple = 8 * l if v else (96 if p == 2 else 12)
        elif p == 2:
            multiple = 24 * l if v else 2304
        else:
            multiple = 48 * l if v else 576
        even_required = p == 2 or not two_torsion
        indices = [e for e in divisors(multiple)
                   if (not even_required or e % 2 == 0)
                   and (not v or v % l or e % l)]
    elif p == l:
        indices = ([(l - 1) * d for d in divisors(level * l)]
                   if v else [l - 1, l * (l - 1), l * l - 1])
    else:
        indices = [level * l // gcd(v, level * l)]
    return selected - max(shifted_cost(l, p, e, selected % (2 * l)) for e in indices)


def cv(l, p, v, k):
    """Exact score over Q(E[4]) for multiplicity k (either 1 or 3)."""
    return _score(l, p, v, k, True)


def ordinary_cubic(l, p, v, k):
    """Down-rounded integer score over Q(E[12]), in units of 1/UNIT."""
    return floor(UNIT * _score(l, p, v, k, False))
