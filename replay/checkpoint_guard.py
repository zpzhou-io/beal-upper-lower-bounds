"""Keep the archived scanner unchanged and protect new local replay checkpoints."""
from contextlib import contextmanager
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import mkdtemp

from check_records import ROOT, validate_state, verify_final


def driver_id():
    """Bind resume to this launcher, its checks and the archived input manifest."""
    return sha256(b"".join(sha256((ROOT / f).read_bytes()).digest()
                           for f in ("SHA256SUMS", "check_records.py", "replay_tail.py",
                                     "checkpoint_guard.py"))).hexdigest()


def digest(data):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(raw.encode("ascii")).hexdigest()


def read_checkpoint(path, p):
    data = json.loads(path.read_text(encoding="utf8"))
    saved = data.pop("checkpoint_sha256", None)
    if saved != digest(data) or data.get("driver_sha256") != driver_id():
        raise ValueError(f"{path}: missing, changed or incompatible checkpoint. "
                         "For a fresh replay use a new --name.")
    validate_state(data, p)
    if data["runs"][-1]["H"] != data["H"]:
        raise ValueError("inconsistent final history entry")
    for r in data["runs"]:
        if len(bytes.fromhex(r.get("native_sha256", ""))) != 32:
            raise ValueError("missing binary digest")
    if not data["open"] and not data["hits"] and data["H"] < data["runs"][0]["first"]:
        verify_final(data, p, archived=False)
    return data


@contextmanager
def protected_run(scanner, out):
    """For one launcher process, save only at normal scheduler boundaries."""
    import engine
    original_store, original_build = scanner.store, scanner.build
    launch = driver_id()
    binary = None

    @lru_cache(maxsize=1)
    def build():
        nonlocal binary
        # The old builder uses an existing library if its filename matches.
        # A new directory guarantees a fresh build, also on Windows.
        folder = Path(mkdtemp(prefix="native-", dir=out))
        source = (ROOT / "sieve.cpp").read_bytes()
        (folder / "sieve.cpp").write_bytes(source)
        previous = engine.ROOT
        try:
            engine.ROOT = folder
            fn = original_build()
        finally:
            engine.ROOT = previous
        (lib,) = [p for p in folder.glob("sieve_*") if p.suffix in (".dll", ".so")]
        binary = sha256(lib.read_bytes()).hexdigest()
        return fn

    def store(path, state):
        # run.run catches KeyboardInterrupt and Exception and calls save(False)
        # while the current job or hit may still be only partly registered.
        # Leave the preceding atomic checkpoint in place in that case.
        if sys.exc_info()[0] is not None:
            return
        if binary is None:
            raise RuntimeError("no library was built")
        state["runs"][-1]["native_sha256"] = binary
        payload = dict(state, driver_sha256=launch)
        payload.pop("checkpoint_sha256", None)
        original_store(path, dict(payload, checkpoint_sha256=digest(payload)))

    scanner.store, scanner.build = store, build
    try:
        yield
    finally:
        scanner.store, scanner.build = original_store, original_build
