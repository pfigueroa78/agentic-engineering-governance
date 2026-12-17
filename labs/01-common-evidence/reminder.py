import argparse
import json
from datetime import time
from pathlib import Path

def save(path, value):
    value = time.fromisoformat(value).strftime("%H:%M")
    path.write_text(json.dumps({"time": value}) + "\n", encoding="utf-8")

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))["time"]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("save", "reopen"))
    parser.add_argument("path", type=Path)
    parser.add_argument("time", nargs="?")
    args = parser.parse_args()
    if args.action == "save":
        if args.time is None:
            parser.error("save requires HH:MM")
        save(args.path, args.time)
    else:
        print(load(args.path))
