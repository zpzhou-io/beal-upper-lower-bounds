"""Match the eight original run summaries to the five checkpoints and timed snapshots."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from check_records import ROOT, ROWS, ORIGINAL_KEYS, checksum_inputs, require, verify_final, run_key

ORIGINAL = "a18069a2805593965fe58195099da7a3244baceeff0d77a2adb1c65d63ef0431"
EXCERPT = "4af18e497fef884acd187ca46c36d8bc538ff746006894eb61e8a3cf3dfc315e"
ORIGINAL_HELPER = "f7c9432072c57b0d4d608a8807366a3c3282486eae98939b989d6ae1ca654de1"
LOGS = ("logs/45-11.txt", "logs/pilots.txt", "logs/extra45.txt")


def compare_helpers(before, after):
    """Check the constant table and every retained function without executing old code."""
    import ast
    names = {"prime", "series", "logpair", "top", "root"}

    def retained(source):
        definitions = {}
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef) and node.name in names:
                definitions[node.name] = ast.dump(node)
            if (isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "C"):
                definitions["C"] = ast.dump(node)
        require(set(definitions) == names | {"C"}, "missing arithmetic definition")
        return definitions

    require(retained(before) == retained(after), "arithmetic definitions have changed")


def compare_source(path, history):
    """Optional check for holders of the original unmodified odd-budget-kit.zip."""
    require(sha256(path.read_bytes()).hexdigest() == ORIGINAL, "wrong source archive")
    with ZipFile(path) as src:
        lines = (line for name in LOGS for line in src.read(name).splitlines(keepends=True))
        require(b"".join(s for s in lines if s.startswith(b"f 45 p ")) == history,
                "history excerpt differs from original logs")
        for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
            digest, name = line.split("  ", 1)
            name = name.removeprefix("./").replace("records/", "states/", 1)
            if name == "archive/__init__.py":  # package marker added at publication
                continue
            if name == "archive/targets.py":
                digest = ORIGINAL_HELPER
                compare_helpers(src.read(name), (ROOT / name).read_bytes())
            require(sha256(src.read(name)).hexdigest() == digest, name)
        for p, expected in ORIGINAL_KEYS.items():
            require(run_key(p, src.read) == expected, f"{p}: original fingerprint mismatch")
    print("PASS all five original fingerprints and the retained arithmetic definitions.")
    print("PASS original inputs, search code, checkpoints and eight log lines.")


def snapshot(p, st):
    """A snapshot records committed work at 60 seconds, before the final batch drains."""
    if p >= 17:
        require(not st["budgets"], f"p={p}: unexpected snapshot")
        return
    require(set(st["budgets"]) == {"60"}, "wrong snapshot times")
    s = st["budgets"]["60"]
    h = 84635 if p == 11 else 899
    require(s["H"] == h and s["closed_odd_inclusive"] == [[h+2, st["upper"]]]
            and not s["hits"], f"p={p}: bad timed coverage")
    if p == 11:
        require(s["next_w"] == h and not s["pending"] and s["inner_done"] == 0,
                "p=11: wrong initial progress")
        return
    require(s["next_w"] == 897 and set(s["pending"]) == {"899"},
            "p=13: wrong incomplete odd part")
    partial = s["pending"]["899"]
    require(len(partial) == 14, "p=13: wrong number of progressions at 899")
    done = total = 0
    for job in partial:
        n = job["job"][5]
        total += n
        end = -1
        for a, b in job["done"]:
            require(end < a <= b < n, "p=13: invalid range of committed offsets")
            done += b - a + 1
            end = b
        first = job["done"][0] if job["done"] else None
        require(job["next_offset"] == (first[1]+1 if first and first[0] == 0 else 0),
                "p=13: invalid next offset")
    require(0 < done < total and done <= s["inner_done"] < st["inner_done"],
            "p=13: wrong partial count")
    print(f"p=13 at 60 seconds: only w=899 open, {done}/{total} positions committed there.")


def check(source=None):
    checksum_inputs()
    history = (ROOT / "history.txt").read_bytes()
    require(sha256(history).hexdigest() == EXCERPT, "changed history.txt")
    if source:
        compare_source(source, history)
    logs = defaultdict(list)
    for line in history.decode("ascii").splitlines():
        words = line.split()
        require(words[::2] == "f p wall cpu H jobs open hits".split() and words[1] == "45",
                "unexpected log format")
        logs[int(words[3])].append((float(words[5]), float(words[7]),
                                  *map(int, words[9::2])))
    require(set(logs) == set(ROWS), "wrong prime list")
    for p, row in ROWS.items():
        data = json.loads((ROOT / "records" / f"45-{p}.json").read_text(encoding="utf8"))
        verify_final(data, p)
        require(len(logs[p]) == len(data["runs"]) == {11:2, 13:3}.get(p, 1),
                f"p={p}: inconsistent run count")
        wall = cpu = 0
        prev_h, prev_jobs = row.upper, 0
        for r, (elapsed, used, h, jobs, active, hits) in zip(data["runs"], logs[p], strict=True):
            wall += r["wall"]
            cpu += r["cpu"]
            require(r["final"] is True and r["workers"] == 6 and hits == 0 and r["H"] == h
                    and row.first-2 <= h <= prev_h and prev_jobs <= jobs <= row.jobs,
                    f"p={p}: inconsistent progress")
            require(round(wall, 2) == elapsed and round(cpu, 2) == used,
                    f"p={p}: mismatched elapsed or CPU time")
            prev_h, prev_jobs = h, jobs
        require(abs(wall-data["wall"]) < 1e-7 and abs(cpu-data["cpu"]) < 1e-7
                and (h, jobs, active) == (row.first-2, row.jobs, 0), "bad final totals")
        snapshot(p, data)
        print(f"p={p}: H at normal returns {[r[2] for r in logs[p]]}")
    require(logs[11][0][2:] == (84633, 0, 0, 0), "p=11: initial jobs recorded")
    require(logs[13][0][2:] == (899,10847,1,0) and logs[13][1][2:] == (713,13195,1,0),
            "p=13: wrong intermediate runs")
    print("PASS all eight run summaries and both 60-second snapshots.")
    print("This check reads records. It does not enumerate any progression.")


if __name__ == "__main__":
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("--source", type=Path, help="optional original odd-budget-kit.zip")
    check(arg.parse_args().source)
