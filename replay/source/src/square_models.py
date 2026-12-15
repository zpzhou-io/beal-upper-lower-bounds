"""Local scores of the two orientations of the square model E_q."""
from functools import cache
from math import floor, gcd
from src.local import UNIT, divisors, shifted_cost


@cache
def score(level, prime, valuation, multiplicity):
    """Return floor(UNIT*f) for an input power of valuation v and multiplicity 1 or 2."""
    if 12 * level + 1 < min(prime, 521) and prime != 521:
        # All inputs of the local ceiling agree with the ones at this prime.
        return score(level, 521, valuation, multiplicity)
    uncancelled = max(valuation - 6, 0) if prime == 2 else valuation
    denominator_v = multiplicity * uncancelled
    selected = denominator_v if prime != level and denominator_v % level else 0
    if prime in (2, 3):
        good_index_bound = 2304 if prime == 2 else 576
        if denominator_v:
            indices = [
                e for e in divisors(48 * level)
                if e % 2 == 0 and (denominator_v % level or e % level)
            ]
        else:
            indices = [e for e in divisors(good_index_bound) if e % 2 == 0]
    elif prime == level:
        if denominator_v:
            indices = [(level - 1) * e for e in divisors(12 * level)]
        else:
            indices = [level - 1, level * (level - 1), level**2 - 1]
    else:
        indices = [12 * level // gcd(12 * level, denominator_v)]
    residue = selected % (2 * level)
    return floor(UNIT * (selected - max(shifted_cost(level, prime, e, residue) for e in indices)))
