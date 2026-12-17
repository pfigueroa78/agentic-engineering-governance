"""Offline EGASE teaching lab. No credentials, deployment, or model API."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = "08:15"
CLAIM = "The candidate restored 08:15 after reopening in this local CLI test."
SCENARIOS = ("current", "missing", "stale")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def run(script, *args):
    return subprocess.run([sys.executable, str(script), *map(str, args)],
                          check=True, capture_output=True, text=True).stdout.strip()

def generate(scenario, out):
    out.mkdir(parents=True, exist_ok=False)
    source = (ROOT / "reminder.py").read_bytes()
    candidate = sha(source)
    write(out / "qsem.json", {
        "options": ["write JSON to disk", "retain value in process memory"],
        "selected": "write JSON to disk",
        "reason": "A new process must be able to load the saved value.",
        "expected_after_reopen": EXPECTED,
        "not_evaluated": ["usability", "durability after system failure"]
    })
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        program = root / "reminder.py"
        # This older synthetic revision is genuinely executed in the stale case.
        executable = source + b"\n# prior synthetic revision\n" if scenario == "stale" else source
        program.write_bytes(executable)
        state = root / "example.json"
        run(program, "save", state, EXPECTED)
        events = [{"action": "save", "time": EXPECTED}]
        if scenario != "missing":
            events.append({"action": "reopen", "time": run(program, "reopen", state)})
    run_id = str(uuid.uuid4())
    observation = out / "observation.json"
    write(observation, {"run_id": run_id, "events": events})
    write(out / "ledger.json", {
        "run_id": run_id,
        "environment": "local Python CLI; synthetic data",
        "executed_revision": sha(executable),
        "observation_sha256": sha(observation.read_bytes())
    })
    write(out / "candidate.json", {"candidate_revision": candidate, "claim": CLAIM})
    print(f"Evidence packet: {out}")

def review(out):
    try:
        candidate, ledger, observations, strategy = [
            read(out / name) for name in
            ("candidate.json", "ledger.json", "observation.json", "qsem.json")
        ]
        if candidate["candidate_revision"] != sha((ROOT / "reminder.py").read_bytes()):
            return "CANDIDATE_MISMATCH", "Use the exact source revision under review."
        if ledger["observation_sha256"] != sha((out / "observation.json").read_bytes()):
            return "EVIDENCE_INTEGRITY", "Regenerate evidence; do not edit generated observations."
        if ledger["run_id"] != observations["run_id"]:
            return "RUN_MISMATCH", "Match the observation to its execution record."
        if ledger["executed_revision"] != candidate["candidate_revision"]:
            return "STALE_EVIDENCE", "Repeat the test on the candidate revision."
        expected = [{"action": "save", "time": strategy["expected_after_reopen"]},
                    {"action": "reopen", "time": strategy["expected_after_reopen"]}]
        if observations["events"] != expected or strategy["expected_after_reopen"] != EXPECTED:
            return "REOPEN_NOT_DEMONSTRATED", "Record a fresh reopen and assert the restored time."
        if candidate["claim"] != CLAIM:
            return "UNSUPPORTED_CLAIM", "Limit the claim to the tested local CLI behavior."
    except (OSError, KeyError, ValueError, TypeError):
        return "EVIDENCE_UNREADABLE", "Generate a complete, readable evidence packet."
    return "READY_FOR_REVIEW", "A human can review the bounded persistence claim."

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("observe")
    gen.add_argument("scenario", choices=SCENARIOS)
    gen.add_argument("packet", type=Path)
    verify = sub.add_parser("verify")
    verify.add_argument("packet", type=Path)
    args = parser.parse_args()
    if args.command == "observe":
        generate(args.scenario, args.packet)
        return 0
    status, next_action = review(args.packet)
    print(json.dumps({"status": status, "supported_claim": CLAIM if status == "READY_FOR_REVIEW" else None,
                      "not_evaluated": ["usability", "production", "release approval"],
                      "next_action": next_action}, indent=2))
    return 0 if status == "READY_FOR_REVIEW" else 1

if __name__ == "__main__":
    sys.exit(main())
