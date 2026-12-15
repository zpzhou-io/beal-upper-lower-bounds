"""Corollary 4.3: verify the uniform bounds and the three rows for (4,5,n)."""
import json
from pathlib import Path

import numpy as np

from src.bounds import SCALE, bound, validate
from src.local import Q, R, hi, lo, primes
from src.square_models import score
from src.states import ARCH, CUB, three_power_states, branches


def joint_bounds(places, groups, index, costs, full_cap, odd_cap, certificates):
    """Add the two square-curve orders after applying the preliminary z bounds."""
    by_prime = dict(zip(places, groups, strict=True))
    primes_to_check = primes(521)
    extended = []
    for p in primes_to_check:
        # The last saved matrix contains all allowed states for larger primes.
        matrix, vals = by_prime.get(p, groups[-1])
        cap = full_cap if p == 2 else min(full_cap, odd_cap)
        keep = vals[:, 2] * int(lo(p)*SCALE) < cap*SCALE
        matrix, vals = matrix[keep], vals[keep]
        extra = [[score(level, p, int(y + z), 2 if (y > 0) == (order == 0) else 1)
                  for order in range(2) for level in CUB] for _, y, z in vals]
        extended.append((np.column_stack((matrix, np.asarray(extra, dtype=np.int64))), vals))
    costs = costs + [6*R(level)*ARCH for _ in range(2) for level in CUB] + [hi(2), hi(2), 0, 0]
    maximum = [Q(0)] * 4
    for even, smallest, branch in branches(primes_to_check, extended, index):
        weights = certificates[f'{even},{smallest}']
        for i, (a, b, odd_only) in enumerate(((0,1,False),(0,1,True),(1,3,True),(3,1,True))):
            targets = [(mat, (a*v[:, 1] + b*v[:, 2])*int(p != 2 or not odd_only))
                       for p, (mat, v) in zip(primes_to_check, branch, strict=True)]
            maximum[i] = max(maximum[i], bound(primes_to_check, costs, targets, weights[i]))
    return maximum


def check():
    records = json.loads((Path(__file__).with_name("data") / "4.3_quartic_quintic.json").read_text())
    table = {"=11": ("217.73","149.73","455.96","844.28"),
             "=13": ("220.12","140.55","433.70","844.28"),
             ">=17": ("222.52","136.67","427.46","847.25")}
    for key in (">=11", *table):
        fixed = key.startswith("=")
        n = int(key.lstrip(">="))
        places, costs, groups, index = three_power_states((4,5,n), fixed)
        z_targets = [(matrix, vals[:, 2]) for matrix, vals in groups]
        full, odd = [validate(places, costs, z_targets, omit, weights)
                     for omit, weights in zip((1,2), records[key]["seed"], strict=True)]
        if key == ">=11":
            assert full <= 246 and odd <= 153
            print("All n >= 11: full height < 246, odd height < 153.")
            continue
        result = joint_bounds(places, groups, index, costs, full, odd, records[key]["joint"])
        assert all(x < Q(y) for x, y in zip(result, table[key], strict=True)), key
        print("n " + key + ": " + ", ".join(table[key]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    check()
