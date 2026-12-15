"""Export the five completed local checkpoints for review without running a search."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

sys.dont_write_bytecode = True
from check_records import ROOT, ROWS, checksum_inputs, verify_final
from checkpoint_guard import driver_id, read_checkpoint


def export(folder):
    """Verify the exact bytes included in the archive, even if a worker is exiting."""
    if folder.resolve() != folder or not folder.is_dir():
        raise ValueError("use an existing local work directory without symbolic links")
    target = folder / "review41.zip"
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"{target} already exists. Move it before exporting again.")
    checksum_inputs()
    manifest = {"driver_sha256": driver_id(), "files": {}}
    data = BytesIO()
    with TemporaryDirectory() as tmp, ZipFile(data, "w", compression=ZIP_DEFLATED) as archive:
        for p in ROWS:
            name = f"45-{p}.json"
            path = folder / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"missing local checkpoint or symbolic link: {path}")
            raw = path.read_bytes()
            copy = Path(tmp) / name
            copy.write_bytes(raw)
            state = read_checkpoint(copy, p)
            verify_final(state, p, archived=False)
            manifest["files"][name] = sha256(raw).hexdigest()
            archive.writestr(name, raw)
        archive.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")
    with ZipFile(data) as archive:
        if archive.testzip() is not None:
            raise ValueError("archive integrity failure")
    # Exclusive creation also protects against a second concurrent export.
    with target.open("xb") as output:
        output.write(data.getvalue())
        output.flush()
        os.fsync(output.fileno())
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", default="audit41", help="local subdirectory under work/")
    args = parser.parse_args()
    if not args.name or not all(c.isalnum() or c in "_-" for c in args.name):
        parser.error("use the same --name as replay_tail.py")
    target = export(ROOT / "work" / args.name)
    print("PASS: five complete local checkpoints, no gaps or recorded hits.")
    print("Review archive:", target)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        sys.exit(f"Export failed: {exc}")
