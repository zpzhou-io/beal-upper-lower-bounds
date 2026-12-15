"""Small independent tests of the native residue sieve for Computation 4.1.

Run python check_native.py from replay/ with NumPy and a C++17 compiler.
The worker builds the distributed source in a fresh temporary directory.
All progressions are synthetic. No archived search interval is rerun.
"""
from contextlib import ExitStack
from functools import lru_cache
from math import gcd, isqrt
from pathlib import Path
import os
import random
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def moduli(degree):
    # Do not use the prime generator or the slice in engine.moduli.
    return [64] + [q for q in range(3, 360, 2)
                   if q % degree == 1
                   and all(q % k for k in range(2, isqrt(q) + 1))]


@lru_cache(None)
def powers(q, degree):
    return {x**degree % q for x in range(q)}


def direct(job, p, off, length, mods):
    # Compute Z - x^4 or Z - y^5 over the integers before reducing.
    # No native tables, CRT, root function or engine.data are used here.
    target = 4 if job.axis == 1 else 5
    Z = job.z**p
    indices = []
    for i in range(off, off + length):
        u = job.start + i * job.step
        other = Z - (u * 2**job.b)**5 if job.axis else Z - u**4
        if all(other % q in powers(q, target) for q in mods):
            indices.append(i)
    return indices


def compare(engine, fn):
    rng = random.Random(20261216)
    count = 0
    for axis in (0, 1):
        degree = 4 if axis else 5
        qs = moduli(degree)
        require(qs == engine.moduli(degree), ("moduli", degree))
        for p in (11, 13, 17, 19, 23):
            for sign in (-1, 1):
                for k, cut in enumerate((1, 3, 7, len(qs))):
                    b = (0, 1, 17, 46)[k]
                    off = rng.randrange(100) + ((1 << 38) if k % 2 else 0)
                    step = 2 if axis else 2**(5*b + 1)
                    start = rng.randrange(1, 10**49, 2)
                    if axis:
                        start = -start
                    n = rng.randrange(201, 602)
                    job = engine.Job(sign * rng.randrange(3, 10**10), b, axis,
                                     start, step, off + n + 8, 10**65)
                    mods = qs[:cut]
                    expected = direct(job, p, off, n, mods)
                    actual = sorted(engine.survivors(fn, job, 45, p, off, n, mods, 13))
                    require(actual == expected, ("residue mismatch", job, p, off, n))
                    count += 1
    print(f"PASS {count} signed residue comparisons at all five exponents.")


def planted(engine, fn):
    # Set p=1 only to manufacture exact identities with prescribed signs.
    # Positive x and odd part of y occur at the first or last index tested.
    count = 0
    for b in (0, 1, 46):
        step = 2**(5*b + 1)
        x = 300 * step + 3
        for sy in (-1, 1):
            y = sy * (x + 2) * 2**b
            z = x**4 + y**5
            require(gcd(x, y) == 1 and z * sy > 0, "bad planted identity")
            for axis in (0, 1):
                value, stride = (y // 2**b, 2) if axis else (x, step)
                for n in (30, 31, 257):
                    off = 3
                    for i in (off, off + n - 1):
                        job = engine.Job(z, b, axis, value - i * stride,
                                         stride, off + n, abs(y) // 2**b)
                        tested, hits = engine.do(fn, job, 45, 1, off, n)
                        require([x, y, z] in hits and [-x, y, z] in hits,
                                ("lost endpoint", b, sy, axis, n, i))
                        if n <= 30:
                            require(tested == n, "direct enumeration")
                        count += 1
    print(f"PASS {count} planted endpoints on both axes, including b=46.")


def limits(engine, fn):
    # Modulo 64, z^11 - x^4 is always 0 here. Every index must survive.
    job = engine.Job(64, 0, 0, 64, 64, 600, 1)
    for n in (127, 128, 129, 257, 513):
        indices = list(engine.survivors(fn, job, 45, 11, 7, n, [64]))
        require(sorted(indices) == list(range(7, 7+n)), ("buffer split", n))
    # 3^11 - 1 is 2 mod 4 and cannot be a fifth power modulo 64.
    # The empty table returns immediately
    # even for a 64-bit length, without traversing any of the indices.
    none = engine.Job(3, 0, 0, 65, 64, 1 << 36, 1)
    require(next(engine.survivors(fn, none, 45, 11, 0, 1 << 36, [64]), None) is None,
            "expected no survivors")
    for n, mods in ((0, [64]), ((1 << 40) + 1, [64]), (3, []), (3, [400])):
        try:
            list(engine.survivors(fn, job, 45, 11, 0, n, mods))
        except RuntimeError:
            continue
        raise ValueError(("invalid input accepted", n, mods))
    print("PASS buffer splitting, zero residues, 64-bit length and error propagation.")


def worker():
    import engine
    with ExitStack() as stack:
        if os.name == 'nt':
            for cmd in ('g++', 'clang++'):
                cc = shutil.which(cmd)
                if cc:
                    stack.enter_context(os.add_dll_directory(str(Path(cc).parent.resolve())))
        engine.ROOT = Path.cwd()
        fn = engine.build()
        compare(engine, fn)
        planted(engine, fn)
        limits(engine, fn)


if __name__ == '__main__':
    if sys.argv[1:] == ['--worker']:
        worker()
    elif len(sys.argv) == 1:
        # Let the worker release the shared library before cleanup on Windows.
        with tempfile.TemporaryDirectory(prefix="check45-") as folder:
            shutil.copyfile(ROOT / 'sieve.cpp', Path(folder) / 'sieve.cpp')
            subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()), '--worker'],
                           cwd=folder, check=True)
    else:
        sys.exit("usage: python check_native.py")
