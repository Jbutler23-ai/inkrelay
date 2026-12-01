import argparse
import json
from pathlib import Path

from .merge import MergeError, materialize, merge_logs


def main():
    parser = argparse.ArgumentParser(description="Merge local rectangle operation logs.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != {"logs"} or not isinstance(data["logs"], list):
            raise MergeError("Input must contain a logs list")
        operations = merge_logs(*data["logs"])
        print(json.dumps({"operation_count": len(operations), "objects": materialize(operations)}, indent=2))
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"inkrelay: {error}\n")


if __name__ == "__main__":
    main()
