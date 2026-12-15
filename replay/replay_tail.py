"""Run or resume one or more of the five (4,5,p) upper intervals."""
import argparse
from contextlib import ExitStack
import math
import os
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
from check_records import ROOT, ROWS, checksum_inputs, validate_state, verify_final
from checkpoint_guard import protected_run, read_checkpoint


def report(path, p):
    row = ROWS[p]
    prefix = f"p={p}  odd [{row.first},{row.upper}]"
    if not path.is_file():
        print(prefix, "NO LOCAL RECORD", flush=True)
        return "missing"
    data = read_checkpoint(path, p)
    intervals = validate_state(data, p)
    if data["hits"]:
        print(prefix, f"HITS FOUND: inspect {path}", flush=True)
        return "hit"
    if data["open"] or data["H"] >= row.first:
        print(prefix, f"PARTIAL  H={data['H']}  open={len(data['open'])}  "
              f"closed={intervals}", flush=True)
        return "partial"
    verify_final(data, p, archived=False)
    print(prefix, f"COMPLETE  H={data['H']}  jobs={data['total_jobs']}  "
          f"exact={data['exact_tests']}  hits=0", flush=True)
    return "finished"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p", type=int, nargs="+", choices=list(ROWS), default=list(ROWS),
                    help="one or more primes, default all five")
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--seconds", type=float, default=600,
                    help="additional seconds per prime, 0 for no time limit")
    ap.add_argument("--status", action="store_true", help="read local progress only")
    ap.add_argument("--name", default="local",
                    help="subfolder of work/ for an independent local run")
    a = ap.parse_args()
    if a.workers < 1 or not math.isfinite(a.seconds) or a.seconds < 0:
        ap.error("workers must be positive and seconds finite and nonnegative")
    if not a.name or not all(c.isalnum() or c in "_-" for c in a.name):
        ap.error("--name can contain only letters, digits, underscores and hyphens")
    if len(set(a.p)) != len(a.p):
        ap.error("each prime may be specified once")
    out = ROOT / "work" / a.name
    if out.resolve() != out:
        ap.error("use a separate local work directory without symbolic links")
    print("Local progress in", out, flush=True)
    checksum_inputs()
    states = []
    with ExitStack() as stack:
        if not a.status:
            if not __debug__:
                ap.error("use Python without -O")
            if os.name == "nt":
                for cmd in ("g++", "clang++"):
                    compiler = shutil.which(cmd)
                    if compiler:
                        stack.enter_context(os.add_dll_directory(str(Path(compiler).parent.resolve())))
            import run as scanner
            out.mkdir(parents=True, exist_ok=True)
            stack.enter_context(protected_run(scanner, out))
        for p in a.p:
            path = out / f"45-{p}.json"
            if path.is_symlink():
                ap.error("local state must be a regular file")
            if not a.status:
                with scanner.locking(path):
                    if path.exists():
                        data = read_checkpoint(path, p)
                        if data["hits"]:
                            raise ValueError(f"inspect the hits in {path} before proceeding")
                    a.first = ROWS[p].first
                    print(f"p={p}  lower endpoint {a.first}  workers {a.workers}", flush=True)
                    scanner.run(45, p, path, a)
            states.append(report(path, p))
    print(f"Complete local intervals: {states.count('finished')}/{len(states)}")
    if "hit" in states:
        sys.exit("A local record contains hits. No exclusion is inferred.")
    if "partial" in states or "missing" in states:
        print("Run again without --status to continue the selected intervals.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Interrupted. Reuse the same command to resume saved progress.")
    except (OSError, ValueError, KeyError, TypeError, ImportError, RuntimeError) as exc:
        sys.exit(f"Replay failed: {exc}")
