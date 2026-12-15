"""Check the comparison table and the coverage of the five archived intervals."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def comparison():
    subprocess.run([sys.executable, "-B", "check_bounds.py"], cwd=ROOT, check=True)
    print("PASS comparison: all 126 rows agree.")


def records():
    subprocess.run([sys.executable, "-B", "check_records.py"], cwd=ROOT/"replay", check=True)
    with (ROOT / "prime_comparison.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["outcome"] == "use search record"]
    if [int(r["p"]) for r in rows] != [11, 13, 17, 19, 23]:
        raise ValueError("unexpected list of exponents with search records")
    needed = covered = 0
    for r in rows:
        p = int(r["p"])
        record = ROOT / "replay" / "records" / f"45-{p}.json"
        data = json.loads(record.read_text(encoding="utf-8"))
        lo, hi = int(r["least_odd_by_bound"]), int(r["upper_odd"])
        a, b = int(r["searched_low"]), int(r["searched_high"])
        if ((r["r"], r["s"]) != ("4", "5") or not (0 < a <= lo <= hi <= b)
                or any(v % 2 != 1 for v in (a, lo, hi, b))
                or data["closed_odd_inclusive"] != [[a, b]]
                or data["H"] != a - 2 or data["open"] or data["hits"]
                or (hi - lo)//2 + 1 != int(r["count_by_comparison"])):
            raise ValueError(f"inconsistent interval for p={p}")
        needed += (hi - lo)//2 + 1
        covered += (b - a)//2 + 1
    if (needed, covered) != (431718, 431868):
        raise ValueError("unexpected totals")
    print("PASS records: all five required intervals lie in the recorded intervals.")
    subprocess.run([sys.executable, "-B", "check_history.py"], cwd=ROOT/"replay", check=True)
    print("PASS history: eight summaries.")
    subprocess.run([sys.executable, "-B", "check_fresh.py"], cwd=ROOT/"replay", check=True)


def audit():
    """Verify domains and test the implementation without searching production blocks."""
    for script, args in (("audit_weights.py", []), ("check_ranges.py", []),
                         ("check_native.py", []), ("test_checkpoints.py", []),
                         ("check_records.py", ["--rebuild"])):
        print(f"Checking {script} ...", flush=True)
        subprocess.run([sys.executable, "-B", script, *args], cwd=ROOT/"replay", check=True)
    print("PASS audit: weights, domains, test cases, scheduling and job totals.")
    print("The historical inner searches were not rerun.")


def integrity():
    """Check the distribution before changing any tracked files or saving notebooks."""
    files = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or path in files or not path.is_file():
            raise ValueError(f"invalid or missing file: {name}")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"file changed: {name}")
        files.add(path)
    if not files:
        raise ValueError("empty checksum list")
    print(f"PASS integrity: {len(files)} files match SHA256SUMS.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("all", "comparison", "records", "integrity", "audit"))
    task = parser.parse_args().task
    if sys.version_info < (3, 10) or not __debug__:
        sys.exit("Use Python 3.10 or later without -O.")
    if task == "integrity":
        integrity()
    if task == "audit":
        audit()
    if task in ("all", "comparison"):
        comparison()
        sys.stdout.flush()
    if task in ("all", "records"):
        records()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL: {exc}")
