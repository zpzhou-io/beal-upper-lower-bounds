"""Verify odd-part bounds for fixed powers using the weights supplied with the chapter."""
import json
from pathlib import Path

import numpy as np

from src.bounds import SCALE, bound, validate
from src.states import ARCH, CUB, three_power_states, branches
from src.local import Q, R, hi, lo, primes
from src.cubic_models import ordinary_cubic

DATA = Path(__file__).resolve().parents[1] / "data"


def fifth_seed(n, fixed, certificates):
    """Verify the full and odd z-power cutoffs before adding the level-12 curves."""
    places, costs, groups, _ = three_power_states((3, 5, n), fixed)
    z_targets = [(matrix, valuations[:, 2]) for matrix, valuations in groups]
    return tuple(validate(places, costs, z_targets, omit, weights)
                 for omit, weights in zip((1, 2), certificates, strict=True))


def local_system(m, n, fixed, limits):
    places, costs, groups, index = three_power_states((3, m, n), fixed)
    by_prime = dict(zip(places, groups))
    all_places = primes(521)
    extended = []
    y_full, z_full, z_odd = limits
    for p in all_places:
        matrix, coords = by_prime.get(p, groups[-1])
        cap = z_full if p == 2 else min(z_full, z_odd)
        log_lower = int(lo(p)*SCALE)
        keep = (coords[:,1]*log_lower < y_full*SCALE) & (coords[:,2]*log_lower < cap*SCALE)
        matrix, coords = matrix[keep], coords[keep]
        scores = [[ordinary_cubic(l, p, int(y+z), 3 if (y>0)==(order==0) else 1)
                   for order in (0,1) for l in CUB] for _,y,z in coords]
        extended.append((np.column_stack((matrix, scores)), coords))
    costs += [6*R(l)*ARCH for _ in (0,1) for l in CUB] + [hi(2), hi(2), 0, 0]
    return all_places, costs, extended, index


def row(m,n,fixed,limits,certificates,full_only=False):
    """The bounds routine checks the infinite prime range and all rounding signs."""
    places, costs, groups, index = local_system(m,n,fixed,limits)
    maxima = {}
    for even,small,branch in branches(places,groups,index):
        weights = certificates[f"{even},{small}"]
        if full_only:
            choices = {"full": (0,1,True,[(1,weights)])}
        else:
            z, mixed_z, mixed_y = weights
            def combine(a,b,left,right):
                return [a*x+b*y for x,y in zip(left,right,strict=True)]
            choices = {
                "odd": (0,1,False,[(1,z)]),
                "sum": (1,1,False,[(4,combine(1,1,mixed_z,mixed_y)),
                                   (3,combine(1,2,mixed_y,z))]),
                "u+3v": (1,3,False,[(1,mixed_z),(3,combine(1,8,mixed_y,z))]),
                "3u+v": (3,1,False,[(1,mixed_y)]),
            }
        for key,(a,b,full,vectors) in choices.items():
            candidates = []
            for divisor,vector in vectors:
                groups_for_target = [
                    (matrix,divisor*(a*vals[:,1]+b*vals[:,2])*int(full or p!=2))
                    for p,(matrix,vals) in zip(places,branch)
                ]
                candidates.append(bound(places,costs,groups_for_target,vector)/divisor)
            maxima[key] = max(maxima.get(key,Q(0)),min(candidates))
    return maxima


def check():
    data = json.loads((DATA/"6.4_fifth.json").read_text())
    # Entries are thousandths. For m=7 the odd-height column is checked by check_seventh().
    caps = {
        5: ((280260,530670,1080450,1046900),(266740,500790,1027660,977480),
            (268570,500140,1033780,972890)),
        7: ((213499,403980,826220,800670),(194148,372210,757770,739790),
            (172213,337230,685960,668640)),
    }
    for m in (5,7):
        family = data[str(m)]
        for n, endpoints in zip((11,13,17), caps[m], strict=True):
            if m==5:
                full, odd = fifth_seed(n,n!=17,family[str(n)]["seed"])
                limits = (1670, full, odd)
            else:
                odd = {11:214,13:195,17:173}[n]
                limits = (550,550,odd)
            values = row(m,n,n!=17,limits,family[str(n)]["joint"])
            for key,endpoint in zip(("odd","sum","u+3v","3u+v"),endpoints,strict=True):
                if key=="odd" and m>=7:
                    continue  # These sharper bounds are checked independently in pairs.py.
                assert values[key]*1000 < endpoint, (m,n,key,values[key])
            exponent = f'n = {n}' if n != 17 else 'n >= 17'
            bounds = ', '.join(f'{e // 1000}.{e % 1000:03d}' for e in endpoints)
            print(f'  m = {m}, {exponent}: n log z_odd, log(y_odd^{m} z_odd^n), '
                  f'log(y_odd^{m} z_odd^(3n)), log(y_odd^{3*m} z_odd^n) < {bounds}')

    # The full-height bounds keep the exponent estimates used in the conclusions.
    fifth = data['5']['tail']
    full, odd = fifth_seed(95,False,fifth['seed'])
    assert full <= 288 and odd <= 216
    assert 216 < 265*lo(3)
    for start,stop in ((288,204),(204,182)):
        result = row(5,265,False,(1670,start,1),fifth['both'],full_only=True)
        assert result['full'] < stop
    assert 182 < 265*lo(2)
    seventh = data['7']['tail']
    result = row(7,95,False,(550,550,1),seventh['both'],full_only=True)
    assert result['full'] < Q('128.12') < 185*lo(2)
