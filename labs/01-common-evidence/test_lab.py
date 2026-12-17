import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from reminder import save, load

ROOT = Path(__file__).resolve().parent

def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "lab.py"), *map(str, args)],
                          capture_output=True, text=True)

class ReminderTest(unittest.TestCase):
    def test_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "state.json"
            save(p, "08:15")
            self.assertEqual(load(p), "08:15")

class GateTest(unittest.TestCase):
    def test_three_decisions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for scenario, code, status in (
                ("current", 0, "READY_FOR_REVIEW"),
                ("missing", 1, "REOPEN_NOT_DEMONSTRATED"),
                ("stale", 1, "STALE_EVIDENCE"),
            ):
                with self.subTest(scenario=scenario):
                    out = Path(tmp) / scenario
                    obs = cli("observe", scenario, out)
                    self.assertEqual(obs.returncode, 0, obs.stderr)
                    result = cli("verify", out)
                    self.assertEqual(result.returncode, code, result.stderr)
                    decision = json.loads(result.stdout)
                    self.assertEqual(decision["status"], status)
                    self.assertIn("usability", decision["not_evaluated"])
                    self.assertEqual(decision["supported_claim"] is not None, code == 0)

    def test_edited_observation_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "packet"
            self.assertEqual(cli("observe", "current", out).returncode, 0)
            with (out / "observation.json").open("a", encoding="utf-8") as f:
                f.write(" ")
            result = cli("verify", out)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["status"], "EVIDENCE_INTEGRITY")

    def test_missing_packet_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = cli("verify", Path(tmp))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["status"], "EVIDENCE_UNREADABLE")

    def test_blind_packets_are_separate_from_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "session"
            cp = subprocess.run(
                [sys.executable, str(ROOT / "blind_review.py"), str(out), "--seed", "4"],
                capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            folder = out / "reviewer-packets"
            keys = json.loads((out / "facilitator-key.json").read_text())
            self.assertEqual({p.name for p in folder.iterdir() if p.is_dir()}, set(keys))
            self.assertEqual({v["decision"] for v in keys.values()},
                             {"READY_FOR_REVIEW", "REOPEN_NOT_DEMONSTRATED", "STALE_EVIDENCE"})
            self.assertTrue((folder / "instructions.txt").is_file())
            self.assertFalse(any(folder.rglob("*key*")))
            for name in keys:
                self.assertRegex(name, r"^packet-[0-9]{2}$")
                self.assertEqual(len(list((folder / name).glob("*.json"))), 4)

if __name__ == "__main__":
    unittest.main()
