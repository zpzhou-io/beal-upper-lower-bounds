"""Small synthetic tests for interrupted scheduling. No compiler or search is used."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import engine
import run as scanner
from check_records import ROWS, Tail
from checkpoint_guard import protected_run, read_checkpoint


class StopAtRegistration(list):
    def __bool__(self):
        raise KeyboardInterrupt()


class StopAtCommit:
    def __radd__(self, value):
        raise RuntimeError("stop after offsets are merged but before hits are stored")


def fake_build():
    (engine.ROOT / "sieve_test.so").write_bytes(b"test only")
    return None


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.file = self.out / "45-23.json"
        self.job = scanner.Job(379, 0, 1, -11, 2, 11, 11)
        self.options = SimpleNamespace(first=227, workers=2, seconds=0, status=False)
        self.visited = []
        switches = [
            patch.dict(ROWS, {23: Tail(227, 379, 1, 1, self.job.N, 0)}),
            patch.multiple(scanner, build=fake_build, CHUNK=2, rows_for=lambda f,p: (),
                           superlist=lambda *args: [379],
                           prepare=lambda *args: [self.job], submitwork=self.process),
            protected_run(scanner, self.out),
        ]
        for context in switches:
            context.__enter__()
            self.addCleanup(context.__exit__, None, None, None)
        scanner.build()
        self.state = scanner.new(45, 23, scanner.digest(45, 23))
        self.state["runs"].append(dict(first=227, H=379, final=False))
        scanner.store(self.file, self.state)

    def process(self, fn, p, f, batch):
        output = []
        for w, i, job, off, n in batch:
            self.visited.extend(range(off, off+n))
            output.append((n, []))
        return output

    def launch(self):
        scanner.run(45, 23, self.file, self.options)

    def test_register(self):
        old = self.file.read_bytes()
        with patch.object(scanner, "prepare", return_value=StopAtRegistration([self.job])):
            with self.assertRaises(KeyboardInterrupt):
                self.launch()
        self.assertEqual(old, self.file.read_bytes())
        self.launch()
        self.assertEqual(sorted(self.visited), list(range(11)))
        self.assertEqual(read_checkpoint(self.file, 23)["H"], 225)

    def test_commit(self):
        old = self.file.read_bytes()
        def crash(fn, p, f, batch):
            return [(StopAtCommit(), ["synthetic hit"]) for _ in batch]
        with patch.object(scanner, "submitwork", side_effect=crash):
            with self.assertRaises(RuntimeError):
                self.launch()
        self.assertEqual(old, self.file.read_bytes())
        self.launch()
        self.assertEqual(sorted(self.visited), list(range(11)))

    def test_resume_holes(self):
        group = [dict(job=list(self.job), done=[[0,1], [4,4]], next_offset=2)]
        self.state.update(next_w=225, open={"379": group}, inner_done=3, total_jobs=1,
                          closed_odd_inclusive=[[227,377]])
        scanner.store(self.file, self.state)
        self.assertEqual(read_checkpoint(self.file, 23)["H"], 379)
        self.launch()
        self.assertEqual(sorted(self.visited), [2,3,5,6,7,8,9,10])
        final = read_checkpoint(self.file, 23)
        self.assertEqual(final["closed_odd_inclusive"], [[227,379]])
        self.assertEqual(final["inner_done"], 11)

    def test_hit_is_a_gap(self):
        def found(fn, p, f, batch):
            return [(n, ["synthetic"] if off == 0 else []) for _,_,_,off,n in batch]
        with patch.object(scanner, "submitwork", side_effect=found):
            self.launch()
        result = read_checkpoint(self.file, 23)
        self.assertEqual(result["H"], 379)
        self.assertEqual(result["closed_odd_inclusive"], [[227,377]])
        self.assertEqual(len(result["hits"]), 1)

    def test_changed_or_legacy(self):
        data = json.loads(self.file.read_text(encoding="utf8"))
        data["exact_tests"] = 42
        self.file.write_text(json.dumps(data), encoding="utf8")
        with self.assertRaises(ValueError):
            read_checkpoint(self.file, 23)
        self.file.write_text(json.dumps(self.state), encoding="utf8")
        with self.assertRaises(ValueError):
            read_checkpoint(self.file, 23)


if __name__ == "__main__":
    unittest.main()
