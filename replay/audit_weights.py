"""Independent, exact check of the 108 conditional height rows for (4,5,p).

Place in replay/ and run python audit_weights.py. Optionally give the replay
directory as the only argument. The checks use the Python standard library.
Inputs: the weights supplied with Corollary 4.3 of the upper-bound paper (v2),
the local formulas of Corollary 2.7, Lemmas 3.1, 3.4, 3.5 and their stated
restrictions, Theorem 4.1 and the initial bound H < 2115. We check the use
of those inputs, not their proofs. No search or imports from the solver.
"""
from fractions import Fraction as F
from functools import cache
import json
from math import ceil, floor, gcd, isqrt
from pathlib import Path
import sys

ROOT = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).resolve().parent
U, W, L = 10**5, 10**6, 10**6
LEVELS = (11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53)
SQUARE = LEVELS[2:10]
PRIMES = tuple(n for n in range(2, 522) if all(n % d for d in range(2, isqrt(n)+1)))


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


@cache
def series(t):
    v = (t - 1)/(t + 1)
    check(0 <= v <= F(1, 3), t)
    lower = 2*sum(v**j/j for j in range(1, 44, 2))
    return lower, lower + 2*v**45/(45*(1-v*v))


@cache
def logs(t):
    # Certify a single integer floor for 10^6 log(t), without floating point.
    t = F(t)
    h = 0
    while t >= 2:
        t /= 2
        h += 1
    a, b = series(t)
    c, d = series(F(2))
    low, high = floor(L*(a+h*c)), ceil(L*(b+h*d))
    check(high == low+1, ('logarithm requires more terms', t))
    return low, high


def term(n, q):
    return n*logs(q)[int(n >= 0)]


@cache
def divisors(n):
    return tuple(x for x in range(1, n+1) if not n % x)


def indices(q, ell, v, mode):
    # The two E_0 fields have odd auxiliary factors 3 and 1, respectively.
    # For the square model the auxiliary factor is 12.
    h = ell * mode
    if q == ell:
        if not v:
            return (ell-1, ell*(ell-1), ell**2-1)
        if mode == 3 and ell % 3 == 1:
            h = ell
        return tuple((ell-1)*a for a in divisors(h))
    if mode == 12 and q in (2, 3):
        if not v:
            return tuple(2*a for a in divisors(1152 if q == 2 else 288))
        return tuple(2*a for a in divisors(24*ell) if v % ell or a % ell)
    if q == 3 and mode == 3:
        if not v:
            return (2, 6, 8)
        return (2, 6, 2*ell, 6*ell) if v % ell else (2, 6)
    return ((2 if q == 2 else 1)*h//gcd(h, v),)


@cache
def correction(q, ell, e, m, good_two):
    # Direct shifted ceiling in (7). All terms in the sum have denominator 2*ell*e.
    a = (e//(q-1))+1
    # The next increment e - (q-1)q^i is negative for i >= bit_length(e).
    b = max(e*i - q**i for i in range(e.bit_length()+1))
    val, n = 0, e
    while n % q == 0:
        n //= q
        val += 1
    # Use d_2=1 for good E_0 at 2, and the general d* elsewhere.
    d = e if good_two else e-1+val*e
    total = 0
    for j in range(1, (ell+1)//2):
        top = max(j*d+(j+1)*a, (j+1)*e*(1+(q == 2)))
        shift = j*j*m*e
        rounded = ceil(F(2*ell*top-shift, 2*ell*e))
        total += (rounded*e + (j+1)*b)*2*ell + shift
    return F(24*total, (ell**2+ell-12)*(ell-1)*e)


@cache
def score(q, ell, v, mode):
    # v is the power valuation after cancellation and multiplicity,
    # in half-units of the denominator valuation for E_0.
    factor = 1 if mode == 12 else 2
    m = v*factor if q != ell and not (q == 2 and mode == 1) and v % ell else 0
    cost = max(correction(q, ell, e, m, q == 2 and mode != 12 and v == 0)
               for e in indices(q, ell, v, mode))
    return floor((m-cost)*U/factor)


@cache
def core(q, x, y, z, joint):
    H = x+y+z
    v = H-4 if q == 2 else H
    coeff = [score(q, ell, v, mode) for mode in (3, 1) for ell in LEVELS]
    coeff.extend(U*n for n in (H, 2*x-H, 2*y-H, 2*z-H))
    if joint:
        a, b = (max(0, y-6), max(0, z-6)) if q == 2 else (y,z)
        coeff.extend(score(q, ell, v, 12) for v in (2*a+b, a+2*b) for ell in SQUARE)
    return tuple(coeff)


def price(ell, mult):
    return F(mult*ell*(ell+5), ell**2+ell-12)*F(logs(F(22,7))[1], L)


SEED = [price(ell, 3) for _ in range(2) for ell in LEVELS] + [2115, 0, 0, 0]
COST = SEED + [price(ell, 6) for _ in range(2) for ell in SQUARE] + [F(logs(2)[1], L)]*2 + [0,0]


def states(q, p, even, limits):
    cap = {2:234, 3:73, 5:51, 7:43, 11:35, 13:35}.get(q, 31)
    check(2*cap*logs(q)[1] < 2115*L, ('initial cap', q))
    if q != 2:
        yield (0,0,0)
    for r, degree in enumerate((4,5,p)):
        if q == 2 and even is not None and r != even:
            continue
        step = 1 if p == 17 and r == 2 else degree
        for v in range(degree, cap+1, step):
            if limits and r == 2 and v*logs(q)[0] >= limits[int(q != 2)]*L:
                continue
            yield tuple(v if t == r else 0 for t in range(3))


def row(p, weights, limits=None, even=None, smallest=None, col=None):
    prices = COST if limits else SEED
    check(len(prices) == len(weights) and all(type(w) is int and w >= 0 for w in weights), 'weights')
    rhs = sum(F(c)*w/W for c,w in zip(prices, weights))
    constant = ceil(rhs*U*W*L)
    table = {}
    if limits:
        i,j = [n for n in range(3) if n != smallest]
        k = (0,0,1,3)[col]
    else:
        k = 0
    by_col = [(n,w) for n,w in enumerate(weights) if w]
    for q in PRIMES:
        if not limits and q > 179:
            break
        local = {}
        for s in states(q, p, even, limits):
            M = core(q, *s, bool(limits))
            if limits:
                M += tuple(U*v for v in (s[i]-s[j],s[j]-s[i],s[smallest]-s[i],s[smallest]-s[j]))
            deficit = (k*s[1] if q != 2 else 0)*U*W - sum(M[n]*w for n,w in by_col)
            if not limits:
                deficit += s[2]*U*W*(q != 2 or col == 0)
            v = s[even] if limits and q == 2 else s[2]
            local[v] = max(local.get(v,deficit),deficit)
        # The local coefficients stabilize once q-1 exceeds 3*53 for
        # the seed bounds or 12*43 after adding the square models.
        if q == (521 if limits else 179):
            check(max(local.values()) <= 0, ('tail', q, p, col))
        elif limits:
            if q != 2:
                constant += term(local[0], q)
        else:
            rhs += F(term(max(local.values()), q), U*W*L)
        table[str(q)] = {str(v):x for v,x in local.items()}
    if not limits:
        return floor(rhs)+1
    return dict(e=even, s=smallest, k=k, c=constant, t=table, tail=521, tag='45joint'+str(col))


def mixed_bound(result, col):
    """Add back the z part of the original target in Corollary 4.3."""
    total = result['c']
    for q in PRIMES:
        values = result['t'][str(q)]
        # At 2 only the full z target contributes, and only for even z.
        coefficient = ((1,1,3,1)[col] if q != 2 else
                       int(col == 0 and result['e'] == 2))
        local = max(d + coefficient*int(v)*U*W for v,d in values.items())
        if q == 521:
            check(local <= 0, ('mixed tail', col))
        else:
            if q != 2:
                total -= term(values['0'], q)
            total += term(local,q)
    return F(total, U*W*L)


def main():
    records = json.loads((ROOT/'source/data/4.3_quartic_quintic.json').read_text())
    for p, key in ((11,'=11'), (13,'=13'), (17,'>=17')):
        data = records[key]
        ceilings = {11: ('217.73','149.73','455.96','844.28'),
                    13: ('220.12','140.55','433.70','844.28'),
                    17: ('222.52','136.67','427.46','847.25')}[p]
        maxima = [F(0)]*4
        limits = tuple(row(p, w, col=j) for j,w in enumerate(data['seed']))
        check(len(limits) == 2 and limits[1] <= limits[0], ('seed',limits))
        rows = json.loads((ROOT/f'raw/weights-45-{p}.json').read_text())
        check(len(rows) == 36, ('wrong row count',p))
        for e in range(3):
            for s in range(3):
                weights = data['joint'][f'{e},{s}']
                check(len(weights) == 4, 'wrong number of vectors')
                for col, w in enumerate(weights):
                    actual = row(p,w,limits,e,s,col)
                    saved = rows[12*e+4*s+col]
                    check(actual == saved, ('row mismatch',p,e,s,col))
                    maxima[col] = max(maxima[col], mixed_bound(actual,col))
        check(all(m < F(c) for m,c in zip(maxima,ceilings)), ('mixed height bound',p,maxima))
        shown = [f'{a}.{b:05}' for m in maxima for a,b in [divmod(ceil(m*10**5),10**5)]]
        print('Maximum bounds, rounded up:', *shown)
        print(f'PASS p {key}, preliminary bounds {limits}, 36 rows, including every state at 521.')
    print('PASS: all 108 rows agree. No integer search was run.')


if __name__ == '__main__':
    main()
