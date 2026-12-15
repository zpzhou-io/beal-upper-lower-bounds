"""Allowed valuations and coefficient matrices for the height inequalities."""
from functools import cache
from itertools import product
from math import floor

import numpy as np

from src.local import Q, R, UNIT, hi, kscore, lo, primes
from src.valuation_bounds import general_cap

GEN = (11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53)
CUB = (17, 19, 23, 29, 31, 37, 41, 43)
ARCH = hi(Q(22, 7))


@cache
def frey(l, p, v, mode):
    return floor(UNIT * kscore(l, p, v, mode))


@cache
def cubic(l, p, v, multiplicity):
    from src.cubic_models import cv

    return floor(UNIT * cv(l, p, v, multiplicity))


def _cubic_cap(p, ordinary):
    # The ordinary row is independent of the narrower 2-torsion bounds.
    thresholds = [(2, 216, 216), (3, 140, 94), (5, 98, 69), (7, 83, 69), (13, 68, 68)]
    for last, old, joint in thresholds:
        if p <= last:
            return old if ordinary else joint
    return 59 if ordinary else 41


def three_power_states(degrees, fixed, *, ordinary=False, variable_middle=False):
    """Return the local matrix and the three power valuations for each prime.

    A variable exponent allows every positive valuation at least its lower
    bound. A fixed exponent allows only multiples. At 2 exactly one entry
    is positive. At an odd prime the all-zero triple is allowed as well.
    """
    quartic = degrees[0] == 4
    use_cubic_caps = degrees[0] == 3 and min(degrees[1:]) >= 7
    height = 2115 if quartic else 3340
    base_levels = [ell for ell in GEN if quartic or ell != 13]
    fields = [("frey6", ell) for ell in base_levels]
    if not ordinary:
        if quartic:
            fields += [("frey2", ell) for ell in base_levels]
        else:
            fields += [(curve, ell) for curve in ("first", "second") for ell in CUB]
    costs = [
        (6 if curve in ("first", "second") else 3) * R(ell) * ARCH
        for curve, ell in fields
    ]
    costs += [Q(height), Q(0), Q(0), Q(0)]
    places = primes(167 if ordinary else 179)
    groups = []
    for p in places:
        limit = floor(height / (2 * lo(p)))
        states = [(0, 0)] if p != 2 else []
        for role, degree in enumerate(degrees):
            cap = limit
            if quartic:
                cap = min(cap, general_cap(p, mu6_only=ordinary))
            elif use_cubic_caps and role > 0:
                cap = min(cap, _cubic_cap(p, ordinary))
            varies = (role == 1 and variable_middle) or (role == 2 and not fixed)
            states.extend((role, v) for v in range(degree, cap + 1, 1 if varies else degree))

        rows, targets = [], []
        for role, v in states:
            row = []
            for curve, ell in fields:
                if curve in ("frey2", "frey6"):
                    row.append(frey(ell, p, v, 2 if curve == "frey2" else 6))
                else:
                    heavy = (role == 1 and curve == "first") or (role == 2 and curve == "second")
                    row.append(cubic(ell, p, v if role else 0, 3 if heavy else 1))
            coordinates = [v if role == j else 0 for j in range(3)]
            rows.append(row + [UNIT * v] + [UNIT * (2 * x - v) for x in coordinates])
            targets.append(coordinates)
        groups.append((np.array(rows, dtype=np.int64), np.array(targets, dtype=np.int64)))
    return places, costs, groups, len(fields)


def branches(places, groups, index, condition=None):
    """Append the four ordering inequalities for each choice of even and smallest power."""
    for even, smallest in product(range(3), repeat=2):
        first, second = [i for i in range(3) if i != smallest]
        branch = []
        for p, (matrix, target) in zip(places, groups, strict=True):
            # The target may be a base valuation or vanish at 2. Recover the
            # original power valuations from H and the columns 2*log(A_i)-H.
            height = matrix[:, index:index + 1]
            differences = matrix[:, index + 1:index + 4]
            coordinates = (height + differences) // (2 * UNIT)
            keep = np.ones(len(target), dtype=bool)
            if p == 2:
                keep &= coordinates[:, even] > 0
            if condition is not None:
                keep &= condition(coordinates)
            values = coordinates[keep]
            delta = UNIT * (values[:, first] - values[:, second])
            augmented = np.column_stack((
                matrix[keep], delta, -delta,
                UNIT * (values[:, smallest] - values[:, first]),
                UNIT * (values[:, smallest] - values[:, second]),
            ))
            branch.append((augmented, target[keep]))
        yield even, smallest, branch
