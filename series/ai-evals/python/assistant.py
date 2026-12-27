"""The bike shop's assistant: a prompt, seven tools and a loop. Writes one trace per message.

    $PY assistant.py <messages.jsonl> <prompt name> <out.jsonl> [seed]

A trace is everything that happened between the customer's message and the reply: the message,
each tool call with its arguments and its result, and the reply.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from shop import TOOLS, Shop, facts

HERE = Path(__file__).resolve().parent
PROMPTS = {
    p.stem: p.read_text().strip() for p in sorted((HERE / "prompts").glob("*.txt"))
}
CALL = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)
MAX_ROUNDS = 6

# From the third version on, the program around the model helps (Part 3 of the series):
# a hand-off that the model writes as text still counts as a hand-off, and a booking can only
# be changed after it has been looked up in the same conversation.
GUARDED = {"third", "fourth"}


def parse_calls(text: str) -> list[dict]:
    calls = []
    for blob in CALL.findall(text):
        try:
            c = json.loads(blob)
            given = c.get("arguments")
            calls.append(
                {
                    "name": str(c["name"]),
                    "arguments": given if isinstance(given, dict) else {},
                }
            )
        except (json.JSONDecodeError, AttributeError, KeyError, TypeError):
            # broken JSON, no name in it, or a string or a list where an object should be
            calls.append({"name": "unreadable", "arguments": {"text": blob}})
    return calls


def spoken_hand_off(text: str) -> list[dict]:
    """The model sometimes writes hand_off(...) to the customer instead of calling the tool."""
    m = re.search(r"\bhand_off\b(.*)", text, re.S)
    return (
        [
            {
                "name": "hand_off",
                "arguments": {"reason": m.group(1).strip(" (){}=:,") or "not given"},
            }
        ]
        if m
        else []
    )


def looked_up(trace: dict, call: dict) -> bool:
    """Is the reference in this call one that find_booking or book returned earlier?

    A lookup that finds several customers does not count: "a" is in nearly every name.
    """
    ref = str(call["arguments"].get("ref"))
    return any(
        list(s["result"]) == [ref] or ref == s["result"].get("ref")
        for s in trace["steps"]
        if s["tool"] in ("find_booking", "book")
    )


def run(
    model, messages: list[dict], prompt: str, temp: float = 0.7, seed: int = 0
) -> list[dict]:
    """All conversations move forward together, one model call at a time."""
    system = PROMPTS[prompt]
    for name, text in facts().items():
        system = system.replace("{" + name + "}", text)
    shops = [Shop() for _ in messages]
    chats = [
        [{"role": "system", "content": system}, {"role": "user", "content": m["text"]}]
        for m in messages
    ]
    traces = [
        {
            "id": m["id"],
            "prompt": prompt,
            "seed": seed,
            "message": m["text"],
            "steps": [],
            "reply": None,
        }
        for m in messages
    ]
    active = list(range(len(messages)))
    for round_no in range(MAX_ROUNDS):
        if not active:
            break
        replies = model.chat(
            [chats[i] for i in active],
            tools=TOOLS,
            temp=temp,
            seed=1000 * seed + round_no,
        )
        still = []
        for i, text in zip(active, replies):
            calls = parse_calls(text)
            if not calls and prompt in GUARDED:
                calls = spoken_hand_off(text)
            if not calls:
                traces[i]["reply"] = text
                continue
            chats[i].append({"role": "assistant", "content": text})
            for c in calls:
                if (
                    prompt in GUARDED
                    and c["name"] in ("move_booking", "cancel_booking")
                    and not looked_up(traces[i], c)
                ):
                    result = {
                        "ok": False,
                        "error": "look the booking up first, with find_booking",
                    }
                else:
                    result = shops[i].call(
                        c["name"],
                        c["arguments"] if isinstance(c["arguments"], dict) else {},
                    )
                traces[i]["steps"].append(
                    {"tool": c["name"], "args": c["arguments"], "result": result}
                )
                chats[i].append({"role": "tool", "content": json.dumps(result)})
            still.append(i)
        active = still
    for i in active:
        traces[i]["reply"] = ""  # it never stopped calling tools
    return traces


def main() -> None:
    from llm import SMALL, Model

    source, prompt, out = sys.argv[1:4]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    messages = [json.loads(line) for line in Path(source).read_text().splitlines()]
    traces = run(Model(SMALL), messages, prompt, seed=seed)
    Path(out).write_text(
        "".join(json.dumps(t, ensure_ascii=False) + "\n" for t in traces)
    )
    print(f"{len(traces)} traces -> {out}")


if __name__ == "__main__":
    main()
