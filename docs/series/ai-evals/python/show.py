"""Print the conversations of one file in cache/ for a person to read, from one number to another."""

import json
import sys
from pathlib import Path


def show(trace: dict) -> str:
    lines = [f"--- {trace['id']} ---", f"customer:  {trace['message']}"]
    for step in trace["steps"]:
        args = ", ".join(f"{k}={v!r}" for k, v in step["args"].items())
        prices = step["tool"] == "price_list"
        result = "(the price list)" if prices else json.dumps(step["result"])
        lines.append(f"    {step['tool']}({args}) -> {result}")
    lines.append(f"assistant: {trace['reply']}")
    return "\n".join(lines)


if __name__ == "__main__":
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    low, high = map(int, sys.argv[2:4]) if len(sys.argv) > 3 else (1, len(rows))
    print("\n\n".join(show(t) for t in rows[low - 1 : high]))
