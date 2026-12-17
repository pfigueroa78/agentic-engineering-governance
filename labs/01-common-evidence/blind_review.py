"""Prepare neutral reviewer packets and a facilitator-only decision key."""
import argparse
import json
import random
from pathlib import Path
from lab import generate, review, SCENARIOS

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="New private exercise directory")
    parser.add_argument("--seed", type=int, help="Optional facilitator reproducibility")
    args = parser.parse_args()
    args.root.mkdir(parents=True, exist_ok=False)
    packets = args.root / "reviewer-packets"
    packets.mkdir()
    scenarios = list(SCENARIOS)
    random.Random(args.seed).shuffle(scenarios)
    key = {}
    for number, scenario in enumerate(scenarios, 1):
        name = f"packet-{number:02d}"
        directory = packets / name
        generate(scenario, directory)
        status, next_action = review(directory)
        key[name] = {"scenario": scenario, "decision": status, "next_action": next_action}
    instructions = """Read the JSON documents in each packet. Work independently.
For each packet state:
1. What claim is supported, if any?
2. What is still unproven?
3. What would you do next?
4. Which files and fields justify your decision?
Report uncertainties. Do not edit evidence. Stop and record your time.
"""
    (packets / "instructions.txt").write_text(instructions, encoding="utf-8")
    key_path = args.root / "facilitator-key.json"
    key_path.write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    print("Give reviewers only reviewer-packets/. Keep facilitator-key.json private.")

if __name__ == "__main__":
    main()
