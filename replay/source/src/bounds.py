"""Weighted local inequalities with fixed integer weights and outward logarithm bounds."""
from math import floor

import numpy as np

from src.local import Q, UNIT, hi, lo

SCALE = 10**6


def bound(places, costs, groups, weights):
    """Return a rational upper bound. The last group represents all larger primes."""
    if len(weights) != len(costs) or any(type(w) is not int or w < 0 for w in weights):
        raise ValueError("Expected one nonnegative integer weight per inequality")
    if len(groups) != len(places) or not groups:
        raise ValueError("Missing local state groups")
    result = sum(Q(cost) * weight / SCALE for cost, weight in zip(costs, weights))
    weight_sum = sum(weights)
    if weight_sum >= 2**62:
        raise OverflowError("Weights exceed the fixed-point range")
    vector = np.asarray(weights, dtype=np.int64)
    for p, (matrix, target) in zip(places, groups):
        if matrix.shape != (len(target), len(costs)) or len(target) == 0:
            raise ValueError(f"Invalid local states at p={p}")
        if matrix.dtype != np.int64 or target.dtype != np.int64:
            raise TypeError("Coefficients and targets must be signed 64-bit integers")
        # Bound dot products, intermediate partial sums, and the subtraction in Python integers.
        largest_entry = max(abs(int(matrix.min())), abs(int(matrix.max())))
        largest_target = max(abs(int(target.min())), abs(int(target.max())))
        if largest_entry * weight_sum + largest_target * UNIT * SCALE >= 2**63:
            raise OverflowError(f"Integer product could overflow at p={p}")
        excess = int((target * (UNIT*SCALE) - matrix @ vector).max())
        if p == places[-1]:
            if excess > 0:
                raise ValueError(f"Positive deficit in the infinite prime range from {p}")
        else:
            result += Q(excess, UNIT*SCALE) * (hi(p) if excess >= 0 else lo(p))
    return result


def validate(places, costs, groups, omit, weights, *, exceptional_upper=None):
    """Strict integer upper bound for the height coprime to omit."""
    masked = [(matrix, target if omit % p else 0*target)
              for p, (matrix, target) in zip(places, groups)]
    upper = bound(places, costs, masked, weights)
    if exceptional_upper is not None:
        upper = max(upper, exceptional_upper)
    return floor(upper) + 1
