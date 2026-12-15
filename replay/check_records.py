"""Check the five archived (4,5,p) suffixes. No integer search is performed."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from typing import NamedTuple

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
RECORDS = ROOT / "records"
VERSION = "Dec09-specialized-v1"
CORE = ("jobs.py", "engine.py", "sieve.cpp", "ranges.py", "screen.py",
        "coeff.py", "archive/targets.py", "run.py")


class Tail(NamedTuple):
    first: int
    upper: int
    odd_parts_with_jobs: int
    jobs: int
    positions: int
    exact_tests: int


ROWS = {
    11: Tail(5001, 815713, 3691, 63597, 1779829575426801, 110002),
    13: Tail(701, 49589, 841, 13396, 3541309955835363, 18794),
    17: Tail(227, 3099, 96, 1174, 18018718183000, 1294),
    19: Tail(227, 1329, 9, 56, 1888972012, 163),
    23: Tail(227, 379, 0, 0, 0, 0),
}
COUNTS = ("completed_with_jobs", "total_jobs", "inner_done", "exact_tests")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checksum_inputs():
    listed = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        value, name = line.split("  ", 1)
        file = ROOT / name
        require(file.is_relative_to(ROOT) and ".." not in file.parts,
                "unexpected path in manifest")
        require(sha256(file.read_bytes()).hexdigest() == value,
                f"file changed: {name}")
        listed.add(file)
    for name in [*CORE, *(f"records/45-{p}.json" for p in ROWS),
                 *(f"raw/weights-45-{p}.json" for p in (11, 13, 17)),
                 "source/data/4.3_quartic_quintic.json"]:
        require(ROOT / name in listed, f"missing manifest entry: {name}")
    return len(listed)


# The distributed records are immutable. These digests were recomputed from
# the original source archive, before the unused table generator was removed.
# check_history.py --source repeats that check. Local runs always use the
# actual bytes of the current files, never the archived digests.
ORIGINAL_KEYS = {
    11: "795f18ada382973256edf8e6c89428117381f8d94ad13f10c089adacca092655",
    13: "0b6f7f6d766b8aac7514946758ee29e276315c4ba68d4f1093ceb53f81a27627",
    17: "ffdf0d9bc13929df1156e0fb1a44bb86a87840a32640918f781b628ff39a11df",
    19: "ffdf0d9bc13929df1156e0fb1a44bb86a87840a32640918f781b628ff39a11df",
    23: "ffdf0d9bc13929df1156e0fb1a44bb86a87840a32640918f781b628ff39a11df",
}


def run_key(p, read=None):
    """Same nine files, in the same order, as run.digest(45,p)."""
    if read is None:
        read = lambda name: (ROOT / name).read_bytes()
    h = sha256()
    for name in (*CORE, f"raw/weights-45-{min(p,17)}.json"):
        h.update(read(name))
    return h.hexdigest()


def validate_state(data, p, *, archived=False):
    row = ROWS[p]
    require((data["version"], data["f"], data["p"], data["upper"]) ==
            (VERSION, 45, p, row.upper), f"{p}: wrong version, signature or bound")
    if archived:
        original = (RECORDS / f"45-{p}.json").read_bytes()
        require(data == json.loads(original), f"{p}: not the archived record")
        require(data["key"] == ORIGINAL_KEYS[p], f"{p}: archived key mismatch")
    else:
        require(data["key"] == run_key(p), f"{p}: local search fingerprint mismatch")
    require(data["runs"] and all(r["first"] == row.first for r in data["runs"]),
            f"{p}: unexpected lower endpoint")
    require(all(type(data[k]) is int and data[k] >= 0 for k in COUNTS),
            f"{p}: invalid count")
    cursor = data["next_w"]
    require(row.first - 2 <= cursor <= row.upper and cursor % 2,
            f"{p}: cursor outside scan")
    require(isinstance(data["open"], dict) and isinstance(data["hits"], list),
            f"{p}: invalid unfinished work or hit list")
    gaps = {int(w) for w in data["open"]} | {h["w"] for h in data["hits"]}
    intervals = []
    lo = cursor + 2
    for w in sorted(gaps):
        require(lo <= w <= row.upper and w % 2, f"{p}: invalid uncovered odd part")
        if lo < w:
            intervals.append([lo, w - 2])
        lo = w + 2
    if lo <= row.upper:
        intervals.append([lo, row.upper])
    require(intervals == data["closed_odd_inclusive"] and
            max(gaps | {cursor}) == data["H"], f"{p}: inconsistent closed intervals")
    return intervals


def verify_final(data, p, archived=True):
    row = ROWS[p]
    intervals = validate_state(data, p, archived=archived)
    require(not data["open"] and not data["hits"], f"{p}: unfinished work or hits")
    require(intervals == [[row.first, row.upper]] and data["H"] == row.first - 2,
            f"{p}: incomplete suffix")
    require(tuple(data[k] for k in COUNTS[:3]) == row[2:5],
            f"{p}: inconsistent counts of odd parts, jobs or positions")
    # During a rerun, stopping partway through a block can change how many
    # small slices go straight to exact testing. The original figure is archival.
    if archived:
        require(data["exact_tests"] == row.exact_tests,
                f"{p}: inconsistent count of exact tests")
        require(all(r["final"] for r in data["runs"]) and
                data["runs"][-1]["H"] == data["H"], f"{p}: inconsistent run history")


def check():
    print(f"Verified {checksum_inputs()} file hashes.")
    from archive.targets import top
    for p, row in ROWS.items():
        milli = {11: 149730, 13: 140550}.get(p, 136670)
        require(top(p, milli) == row.upper, f"{p}: wrong strict upper endpoint")
        data = json.loads((RECORDS / f"45-{p}.json").read_text(encoding="utf8"))
        verify_final(data, p)
        print(f"p={p}  odd [{row.first},{row.upper}]  H={data['H']}  "
              f"jobs={row.jobs}  exact={row.exact_tests}  hits=0  open=0")
    print("Archived records match their file hashes and saved fingerprints.")
    print("Use check_history.py --source with the original archive to recalculate those fingerprints.")
    print("This record check does not repeat the integer searches.")


def rebuild():
    from coeff import generate45, getrows
    from jobs import domain
    for p in (11, 13, 17):
        weights = list(generate45(p))
        require(len(weights) == 36 and weights == getrows(45, p),
                f"{p}: reconstructed weights disagree")
        print(f"p={p}{' and higher' if p == 17 else ''}: 36 weight rows agree.",
              flush=True)
    for p, row in ROWS.items():
        count = jobs = positions = 0
        required = [0, 0, 0]
        digest = sha256()
        prev = row.upper + 2
        for w, group in domain(45, p, row.first, row.upper):
            require(row.first <= w < prev and w % 2, f"{p}: odd part out of order")
            prev = w
            count += 1
            jobs += len(group)
            length = sum(j.N for j in group)
            positions += length
            if p != 13 or w >= 1001:
                required[0] += 1
                required[1] += len(group)
                required[2] += length
            for j in group:
                digest.update((",".join(map(str, (p, w, *j))) + "\n").encode("ascii"))
        print(f"p={p}  reconstructed job list SHA-256={digest.hexdigest()}")
        if p == 13:
            require(required[:2] == [693, 9822], "wrong restricted counts for p=13")
            print("p=13  required range [1001,49589]  odd parts, jobs, positions:", *required)
        require((count, jobs, positions) == row[2:5],
                f"{p}: job-list totals disagree")
        print(f"p={p}  odd parts with jobs={count}  jobs={jobs}  positions={positions}",
              flush=True)
    print("All 108 rows and the five job-list totals agree. No inner sieve was run.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", action="store_true",
                        help="rebuild weights and progressions in memory (requires NumPy)")
    args = parser.parse_args()
    try:
        check()
        if args.rebuild:
            rebuild()
    except (OSError, ValueError, KeyError, ImportError) as exc:
        sys.exit(f"Check failed: {exc}")
