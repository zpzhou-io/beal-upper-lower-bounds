"""Check the outer filter and the two progression formulas, without searching.

Run with Python 3.10+ and NumPy. Place beside jobs.py or pass the replay
directory as the argument. Uses the stored height tables and their directed
logarithms. Does not validate the tables or perform the inner sieve.
"""
from math import gcd, isqrt
from pathlib import Path
import sys

sys.dont_write_bytecode = True
where = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).parent
sys.path.insert(0, str(where.resolve()))
from coeff import getrows, term
from jobs import paths, exact, fourth_residues, iroot
from screen import superlist


def check(ok, message):
    if not ok:
        raise ValueError(message)


def support(p):
    """A missing odd valuation in one row must be absent in every row."""
    rows = getrows(45, min(p, 17))
    check(len(rows) == 36, 'height table length')
    for row in rows:
        check(row['tail'] == 521 and max(row['t'][521].values()) <= 0, 'tail')
        check(list(row['t']) == sorted(rows[0]['t']), 'order of primes')
        for q, d in row['t'].items():
            if q != 2:
                check(d.keys() == rows[0]['t'][q].keys() and 0 in d, (p, q))
    return rows


def outer(p, low, high):
    """For every discarded w, test the second row of weights directly.

    This check uses neither the slope L nor the table of bonuses. It factors
    w and substitutes its exact valuations into the nine inequalities.
    """
    rows = support(p)
    selected = [r for r in rows if r['tag'] == '45joint1']
    check({(r['e'], r['s']) for r in selected} ==
          {(i, j) for i in range(3) for j in range(3)}, 'orderings')
    check(all(r['k'] == 0 for r in selected) and len(selected) == 9, 'weight row')
    base = [r['c'] + term(max(r['t'][2].values()), 2) for r in selected]
    kept = list(superlist(45, p, low, high, rows))
    check(kept == sorted(set(kept), reverse=True), 'outer order or duplicates')
    check(all(low <= w <= high and w % 2 for w in kept), 'odd range')
    keep = set(kept)
    divisor = [0]*(high+1)
    for q in range(3, isqrt(high)+1, 2):
        if divisor[q] == 0:
            for n in range(q*q, high+1, 2*q):
                divisor[n] = q
    delta = {}
    ruled_out = outside = 0
    for w in range(low, high+1, 2):
        if w in keep:
            continue
        rhs = base.copy()
        n = w
        while n > 1:
            q = divisor[n] or n
            j = 0
            while n % q == 0:
                n //= q
                j += 1
            if (q,j) not in delta:
                values = []
                for row in selected:
                    table = row['t'][min(q,521)]
                    if p*j not in table:
                        break
                    v = term(table[p*j], q)
                    if q < 521:
                        v -= term(table[0], q)
                    values.append(v)
                delta[q,j] = values
            changes = delta[q,j]
            if not changes:
                outside += 1
                break
            for i in range(9):
                rhs[i] += changes[i]
        else:
            check(max(rhs) < 0, ('possible false rejection', p, w, rhs))
            ruled_out += 1
    check(len(keep) + outside + ruled_out == (high-low)//2+1, 'outer count')
    print(f'p={p}: kept {len(keep)}, unsupported valuations {outside}, '
          f'negative in all nine orderings {ruled_out}.')


def progression_examples():
    # Exact signed integer roots, including neighbors of negative fifth powers.
    for r in (4,5,15):
        for a in (0,1,2,17,2**65+1,2**141-1):
            for sign in ((1,-1) if r%2 else (1,)):
                for off in (-1,0,1):
                    n = sign*a**r + off
                    if n < 0 and r == 4:
                        continue
                    z = iroot(n,r)
                    check(z**r <= n < (z+1)**r, ('root', n, r))
    # For m>=6 the fourth-power map on units mod 2^m has kernel of size 8.
    for Z in (17, -15, 17**11, (-15)**13, 257**23):
        residues = fourth_residues(Z)
        for b in range(1,47):
            h = 1 << (5*b)
            roots = residues[b]
            check(len(set(roots)) == len(roots) == 8, ('root count', Z,b))
            check(all(0 <= x < 2*h and (x**4-Z)%(2*h) == h for x in roots),
                  ('root lifting', Z,b))
    # Synthetic p=1 cases exercise exact solutions at both signs and at T.
    hit = 0
    used = set()
    for b in (0,1,2,3,7,17,46):
        for x in (2,3,5,7,17):
            for t in (-23,-5,-3,3,5,23):
                y = t << b
                z = x**4+y**5
                if abs(z) <= 1 or gcd(x,y) != 1:
                    continue
                found = 0
                for job in paths(45,1,z,b,abs(t)):
                    v = t if job.axis else x
                    i, rem = divmod(v-job.start, job.step)
                    if rem or not 0 <= i < job.N:
                        continue
                    check(exact(job,45,1,i) == [[x,y,z],[-x,y,z]], ('exact', job,i))
                    found += 1
                    used.add(job.axis)
                check(found == 1, ('multiplicity', x,y,z,found))
                hit += 1
    check(used == {0,1}, 'both coordinate choices required')
    print(f'Integer roots, 230 sets of dyadic roots and {hit} planted solutions passed.')


if __name__ == '__main__':
    progression_examples()
    for p in (17,19,23):
        support(p)
    outer(11,5001,815713)
    outer(13,701,49589)
    print('PASS ranges. The inner progressions were not searched.')
