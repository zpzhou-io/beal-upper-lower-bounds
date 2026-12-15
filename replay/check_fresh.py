"""Compare the supplied rerun with the five original records, preserving both."""
import json
from hashlib import sha256

from check_records import ROOT, ROWS, RECORDS, checksum_inputs, require, verify_final
from checkpoint_guard import driver_id, read_checkpoint


def main():
    checksum_inputs()
    fresh = ROOT.parent / "results" / "fresh"
    manifest = json.loads((fresh / "manifest.json").read_text(encoding="utf8"))
    expected = {f"45-{p}.json" for p in ROWS}
    require(set(manifest["files"]) == expected, "wrong set of rerun records")
    require(manifest["driver_sha256"] == driver_id(), "wrong rerun driver")
    keys = ("f", "p", "upper", "H", "closed_odd_inclusive", "open", "hits",
            "completed_with_jobs", "total_jobs", "inner_done", "exact_tests")
    for p in ROWS:
        name = f"45-{p}.json"
        path = fresh / name
        require(sha256(path.read_bytes()).hexdigest() == manifest["files"][name],
                f"{name}: rerun file hash mismatch")
        data = read_checkpoint(path, p)
        verify_final(data, p, archived=False)
        old = json.loads((RECORDS / name).read_text(encoding="utf8"))
        verify_final(old, p, archived=True)
        for key in keys:
            require(data[key] == old[key], f"{name}: different {key}")
    print("PASS: all five rerun records match the original intervals and counts.")
    print("Each interval is complete, with no hits. This check only reads saved data.")


if __name__ == "__main__":
    main()
