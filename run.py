"""Recompute the comparisons, check the search results and verify Appendix A."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def comparison():
    """Compare CSV fields, allowing equivalent quoting and line endings."""
    from check_bounds import comparison as compute_table

    expected = list(csv.reader(io.StringIO(compute_table())))
    with (ROOT / "prime_comparison.csv").open(encoding="utf-8-sig", newline="") as f:
        actual = list(csv.reader(f))
    if len(actual) != len(expected):
        raise ValueError("prime_comparison.csv: wrong number of rows")
    for line, (saved, computed) in enumerate(zip(actual, expected, strict=True), 1):
        if saved != computed:
            raise ValueError(f"prime_comparison.csv: mismatch at line {line}")
    print("PASS comparison: recomputed all 126 cases.", flush=True)


def check_result(path, p, row):
    """Check a completed interval against its expected mathematical results."""
    from replay.check_records import COUNTS, VERSION

    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        for key, wanted in (("version", VERSION), ("f", 45), ("p", p),
                            ("upper", row.upper), ("H", row.first - 2),
                            ("next_w", row.first - 2), ("open", {}), ("hits", []),
                            *zip(COUNTS, row[2:], strict=True)):
            if type(data[key]) is not type(wanted) or data[key] != wanted:
                raise ValueError(f"unexpected {key}, expected {wanted}")
        interval = data["closed_odd_inclusive"]
        if interval != [[row.first, row.upper]] or any(type(n) is not int for n in interval[0]):
            raise ValueError("wrong completed interval")
        runs = data["runs"]
        if not isinstance(runs, list) or not runs:
            raise ValueError("no completed runs")
        last = row.upper
        for run in runs:
            if (not isinstance(run, dict) or run["final"] is not True
                    or type(run["first"]) is not int or run["first"] != row.first
                    or type(run["H"]) is not int or run["H"] % 2 != 1
                    or not data["H"] <= run["H"] <= last):
                raise ValueError("inconsistent run coverage")
            last = run["H"]
        if last != data["H"]:
            raise ValueError("incomplete final run")
    except (KeyError, ValueError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc


def results():
    """Match both sets of saved results to the required ranges and counts."""
    from replay.archive.targets import top
    from replay.check_records import ROWS

    with (ROOT / "prime_comparison.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["outcome"] == "use search record"]
    if [int(r["p"]) for r in rows] != [11, 13, 17, 19, 23]:
        raise ValueError("unexpected list of exponents with search records")
    needed = covered = 0
    for r in rows:
        p = int(r["p"])
        row = ROWS[p]
        lo, hi = int(r["least_odd_by_bound"]), int(r["upper_odd"])
        a, b = int(r["searched_low"]), int(r["searched_high"])
        if ((r["r"], r["s"]) != ("4", "5") or not (0 < a <= lo <= hi <= b)
                or any(v % 2 != 1 for v in (a, lo, hi, b))
                or (a, b) != (row.first, row.upper)
                or top(p, {11: 149730, 13: 140550}.get(p, 136670)) != b
                or (hi - lo)//2 + 1 != int(r["count_by_comparison"])):
            raise ValueError(f"inconsistent interval for p={p}")
        for directory in (ROOT / "replay" / "records", ROOT / "results" / "fresh"):
            check_result(directory / f"45-{p}.json", p, row)
        needed += (hi - lo)//2 + 1
        covered += (b - a)//2 + 1
        print(f"p={p}: both records cover [{lo}, {hi}] with {row.exact_tests} "
              f"exact tests in [{a}, {b}], no hits or unfinished work.")
    if (needed, covered) != (431718, 431868):
        raise ValueError("unexpected totals")
    print("PASS results: checked both sets of saved counts and intervals. "
          "The sieve was not rerun.", flush=True)


def records():
    """Retain the strict provenance checks for the archived searches."""
    for script in ("check_records.py", "check_history.py", "check_fresh.py"):
        subprocess.run([sys.executable, "-B", script], cwd=ROOT / "replay", check=True)
    results()


def audit():
    """Verify domains and test the implementation without searching production blocks."""
    for script, args in (("audit_weights.py", []), ("check_ranges.py", []),
                         ("check_native.py", []), ("test_checkpoints.py", []),
                         ("check_records.py", ["--rebuild"])):
        print(f"Checking {script} ...", flush=True)
        subprocess.run([sys.executable, "-B", script, *args], cwd=ROOT/"replay", check=True)
    print("PASS audit: weights, domains, test cases, scheduling and job totals.")
    print("The historical inner searches were not rerun.")


def check_manifest(directory):
    """Verify one SHA256SUMS file relative to the directory that contains it."""
    names = set()
    for line in (directory / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = (directory / name).resolve()
        if not path.is_relative_to(directory) or not path.is_file():
            raise ValueError(f"invalid or missing file: {name}")
        relative = path.relative_to(directory).as_posix()
        if relative in names:
            raise ValueError(f"duplicate checksum entry: {name}")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"file changed: {path.relative_to(ROOT)}")
        names.add(relative)
    return names


def integrity():
    """Check the fixed archive and the files identified by its search manifest."""
    expected = {
        "history/five-signatures-v1.pdf", "history/statement-all.pdf",
        "replay/history.txt", "replay/SHA256SUMS",
    }
    if check_manifest(ROOT) != expected:
        raise ValueError("unexpected entries in the archive checksum list")
    search_files = check_manifest(ROOT / "replay")
    if len(search_files) != 27:
        raise ValueError("expected 27 archived search files")
    print("PASS integrity: two historical PDFs, the run log, the search manifest "
          "and all 27 archived search files match their checksums.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "task", choices=("all", "comparison", "records", "integrity", "audit"),
        help=("all checks calculations and saved results without a replay. "
              "comparison checks the bounds. records also checks search provenance. "
              "integrity checks archive hashes. audit tests the implementation."),
    )
    task = parser.parse_args().task
    if sys.version_info < (3, 10) or not __debug__:
        sys.exit("Use Python 3.10 or later without -O.")
    try:
        if task == "all":
            comparison()
            results()
            subprocess.run([sys.executable, "-B", "paper/check_octic.py"],
                           cwd=ROOT, check=True)
            print("PASS: comparisons, saved search results and Appendix A arithmetic.")
        else:
            {"comparison": comparison, "records": records,
             "integrity": integrity, "audit": audit}[task]()
    except (OSError, ValueError, KeyError, csv.Error, ImportError,
            subprocess.CalledProcessError) as exc:
        label = {"integrity": "archive integrity", "records": "records and provenance",
                 "all": "computational checks"}.get(task, task)
        sys.exit(f"FAIL ({label}): {exc}")


if __name__ == "__main__":
    main()
