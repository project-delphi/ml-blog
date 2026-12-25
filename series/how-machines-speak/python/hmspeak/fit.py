"""Part 11: a small table of ways to make speech, and the filter that reads it.

The table is the source of truth for the lab. ``write_fitdata()`` writes it to
``widgets/fitdata.js``; ``widgets/fitkit.js`` holds the same filter in JavaScript, and
``checks/ref/fit.json`` (written by ``hmspeak.runs.refs``) lets node compare the two.

Every fact carries how it is known:

- ``measured``: timed or counted on this series' own machine (``cache/bench.json``,
  written by the optional benchmark ``python/synth/bench_local.py``);
- ``sourced``: stated in the owner's own documents or in a paper, read on ``READ_ON``;
- ``unverified``: nothing was found, or it was not checked. Its value is ``None``.

A fact's value is ``True``, ``False``, a number, or ``None``. The filter never guesses:
an unverified fact can neither pass a hard requirement nor fail it.

    python -m hmspeak.fit        # rewrites widgets/fitdata.js
"""

from __future__ import annotations

import json
import statistics
from typing import Any

from hmspeak import paths

READ_ON = "2026-12-24"
MACHINE = "an Apple M1 Pro laptop, CPU only"
LANGUAGES: dict[str, str] = {
    "en": "English",
    "es": "Spanish",
    "hi": "Hindi",
    "ja": "Japanese",
    "yo": "Yoruba",
}

#: The hard requirements, in the order the lab shows them. ``kind`` says how one is edited.
CONSTRAINTS: list[dict[str, str]] = [
    {
        "key": "offline",
        "kind": "switch",
        "label": "Must work with no network",
        "short": "no network",
    },
    {
        "key": "keep",
        "kind": "switch",
        "label": "Text must stay on your own machines",
        "short": "text stays",
    },
    {
        "key": "nogpu",
        "kind": "switch",
        "label": "Must run without a graphics card",
        "short": "no graphics card",
    },
    {
        "key": "wait",
        "kind": "limit",
        "label": "Longest wait for the first audio",
        "short": "wait",
        "unit": "ms",
    },
    {
        "key": "space",
        "kind": "limit",
        "label": "Largest download you can store",
        "short": "download",
        "unit": "MB",
    },
    {"key": "language", "kind": "choice", "label": "Language", "short": "language"},
    {
        "key": "person",
        "kind": "switch",
        "label": "Must speak in one named person's voice, with their consent",
        "short": "a person's voice",
    },
    {
        "key": "fix",
        "kind": "switch",
        "label": "Must let you fix a pronunciation by hand",
        "short": "fix a word",
    },
    {
        "key": "sell",
        "kind": "switch",
        "label": "Must be allowed in a product you sell",
        "short": "commercial use",
    },
]

#: Ways to order the options that survive. An order never excludes anything.
ORDERS: list[dict[str, str]] = [
    {"id": "listed", "name": "as listed"},
    {"id": "evidence", "name": "most measured facts first"},
    {"id": "space", "name": "smallest download first"},
    {"id": "wait", "name": "shortest wait first"},
]

START_NEEDS: dict[str, Any] = {
    "offline": False,
    "keep": False,
    "nogpu": False,
    "wait": None,
    "space": None,
    "language": "en",
    "person": False,
    "fix": False,
    "sell": False,
}


def _fact(v: bool | float | None, how: str, say: str, ask: str = "") -> dict[str, Any]:
    """One cell of the table. ``ask`` is how to settle it when it is unverified."""
    if (v is None) != (how == "unverified"):
        raise ValueError(f"a fact is None exactly when it is unverified: {say}")
    return {"v": v, "how": how, "say": say, "ask": ask}


def _bench() -> dict[str, Any]:
    """The benchmark record that Part 10 also reads."""
    return json.loads((paths.CACHE / "bench.json").read_text(encoding="utf-8"))


def timings(system: str) -> dict[str, float]:
    """Milliseconds for the 45-character test sentence: the first run, and the later ones."""
    short = _bench()["systems"][system]["texts"]["short"]
    return {
        "first": round(short["first_seconds"] * 1000),
        "warm": round(statistics.median(short["warm_seconds"]) * 1000),
        "audio": short["audio_seconds"][0],
        "characters": short["characters"],
    }


def options() -> list[dict[str, Any]]:
    """The option table. Measured cells are filled from the benchmark record."""
    bench = _bench()["systems"]
    es, pi, ko = timings("espeak"), timings("piper"), timings("kokoro")
    espeak_mb = bench["espeak"]["data_megabytes"]
    # sizes of the files timed in Part 10, counted on disk on the day of the benchmark:
    # 114,199,011 bytes for the Piper voice; 325,532,387 + 28,214,398 bytes for Kokoro
    piper_mb = 114.2
    kokoro_mb = 353.7

    def here(what: str) -> str:
        return f"{what} on {MACHINE}"

    return [
        {
            "id": "espeak",
            "name": "eSpeak NG 1.52.0",
            "short": "eSpeak NG",
            "kind": "rules, no neural network; runs on the device",
            "who": "an open project; screen readers bundle it",
            "caveat": "Its own README says the speech is not as natural as voices built from recordings. A filter cannot hear that.",
            "facts": {
                "offline": _fact(
                    True,
                    "measured",
                    "an installed program; it spoke the test sentences here with nothing downloaded",
                ),
                "keep": _fact(True, "measured", "runs on your machine"),
                "nogpu": _fact(True, "measured", "ran on a CPU"),
                "wait": _fact(
                    es["warm"],
                    "measured",
                    here(
                        f"{es['warm']} ms for a {es['characters']}-character sentence ({es['first']} ms the first time)"
                    ),
                ),
                "space": _fact(
                    espeak_mb,
                    "measured",
                    f"{espeak_mb} MB of data in the copy installed here, all languages together",
                ),
                "language": {
                    "en": _fact(
                        True, "measured", "spoke the English test sentences here"
                    ),
                    "es": _fact(
                        True,
                        "sourced",
                        "in the voice list of the installed copy; not listened to",
                    ),
                    "hi": _fact(
                        True,
                        "sourced",
                        "in the voice list of the installed copy; not listened to",
                    ),
                    "ja": _fact(
                        True,
                        "sourced",
                        "in the voice list of the installed copy; not listened to",
                    ),
                    "yo": _fact(
                        False,
                        "sourced",
                        "no Yoruba voice in the list of version 1.52.0",
                    ),
                },
                "person": _fact(
                    False,
                    "sourced",
                    "its voices are made by rules, not from a person's recordings",
                ),
                "fix": _fact(
                    True,
                    "sourced",
                    "accepts SSML mark-up, by its own account not completely",
                ),
                "sell": _fact(
                    True,
                    "sourced",
                    "GPL version 3 or later: selling is allowed, and shipping the program inside a product brings the licence's sharing terms",
                ),
            },
        },
        {
            "id": "piper",
            "name": "Piper, voice en_US-ljspeech-high",
            "short": "Piper",
            "kind": "a small neural model; runs on the device",
            "who": "an open project, built for a home assistant",
            "caveat": "Timed here on a laptop. On a Raspberry Pi its makers report 1.6 seconds of speech for each second of work, with medium-quality voices; this voice is a high-quality one.",
            "facts": {
                "offline": _fact(
                    True,
                    "measured",
                    "spoke the test sentences here from one local file",
                ),
                "keep": _fact(True, "measured", "runs on your machine"),
                "nogpu": _fact(True, "measured", "ran on a CPU"),
                "wait": _fact(
                    pi["warm"],
                    "measured",
                    here(
                        f"{pi['warm']} ms for a {pi['characters']}-character sentence ({pi['first']} ms the first time)"
                    ),
                ),
                "space": _fact(
                    piper_mb, "measured", f"one voice file of {piper_mb} MB"
                ),
                "language": {
                    "en": _fact(
                        True, "measured", "spoke the English test sentences here"
                    ),
                    **{
                        code: _fact(
                            None,
                            "unverified",
                            "this voice speaks US English only; Piper's other voices were not checked here",
                            f"look for a Piper voice in {name} and listen to it",
                        )
                        for code, name in LANGUAGES.items()
                        if code != "en"
                    },
                },
                "person": _fact(
                    False,
                    "sourced",
                    "one fixed voice, trained on one reader's public-domain recordings",
                ),
                "fix": _fact(
                    None,
                    "unverified",
                    "it turns text into sounds with eSpeak NG; a way to hand it your own sounds was not checked",
                    "check whether it accepts phonemes you write yourself",
                ),
                "sell": _fact(
                    True,
                    "sourced",
                    "the program is GPL version 3 or later, with the same sharing terms as eSpeak NG; the voice's recordings are public domain",
                ),
            },
        },
        {
            "id": "kokoro",
            "name": "Kokoro-82M 1.0, ONNX files",
            "short": "Kokoro",
            "kind": "a small neural model; runs on the device",
            "who": "one developer's open weights; other companies host them too",
            "caveat": "Its card says it rushes on long passages, and that languages other than English are thin.",
            "facts": {
                "offline": _fact(
                    True,
                    "measured",
                    "spoke the test sentences here from two local files",
                ),
                "keep": _fact(True, "measured", "runs on your machine"),
                "nogpu": _fact(True, "measured", "ran on a CPU"),
                "wait": _fact(
                    ko["warm"],
                    "measured",
                    here(
                        f"{ko['warm']} ms for a {ko['characters']}-character sentence ({ko['first']} ms the first time)"
                    ),
                ),
                "space": _fact(
                    kokoro_mb,
                    "measured",
                    f"{kokoro_mb} MB: the full-precision weights and the voices file",
                ),
                "language": {
                    "en": _fact(
                        True, "measured", "spoke the English test sentences here"
                    ),
                    "es": _fact(
                        True,
                        "sourced",
                        "one of its 8 languages; its card calls the others thin beside English",
                    ),
                    "hi": _fact(
                        True,
                        "sourced",
                        "one of its 8 languages; its card calls the others thin beside English",
                    ),
                    "ja": _fact(
                        True,
                        "sourced",
                        "one of its 8 languages; its card calls the others thin beside English",
                    ),
                    "yo": _fact(False, "sourced", "not among its 8 languages"),
                },
                "person": _fact(
                    False, "sourced", "54 voices ship with it; it does not clone"
                ),
                "fix": _fact(
                    True,
                    "sourced",
                    "the ONNX files take sounds, not spelling, so you can write a word's sounds yourself",
                ),
                "sell": _fact(True, "sourced", "Apache-2.0, code and weights"),
            },
        },
        {
            "id": "qwen",
            "name": "Qwen3-TTS-12Hz-1.7B",
            "short": "Qwen3-TTS",
            "kind": "a large open model; runs on your own server",
            "who": "a large lab's open weights",
            "caveat": "Not run for this series. Every cell is its authors' statement, and they do not name their test hardware.",
            "facts": {
                "offline": _fact(
                    True,
                    "sourced",
                    "its weights can be downloaded, so no network is needed afterwards; not run here",
                ),
                "keep": _fact(True, "sourced", "runs on a server you control"),
                "nogpu": _fact(
                    None,
                    "unverified",
                    "its authors publish no memory need and no test hardware",
                    "try it on the machine you have and time one sentence",
                ),
                "wait": _fact(
                    None,
                    "unverified",
                    "its authors report 101 ms to a first packet of audio, on hardware they do not name, and the released package does not stream",
                    "time one sentence on your own server",
                ),
                "space": _fact(
                    4500,
                    "sourced",
                    "about 4.5 GB: 3.8 GB of weights and a 0.7 GB tokenizer",
                ),
                "language": {
                    "en": _fact(True, "sourced", "one of its 10 languages"),
                    "es": _fact(True, "sourced", "one of its 10 languages"),
                    "hi": _fact(False, "sourced", "not among its 10 languages"),
                    "ja": _fact(True, "sourced", "one of its 10 languages"),
                    "yo": _fact(False, "sourced", "not among its 10 languages"),
                },
                "person": _fact(
                    True,
                    "sourced",
                    "clones from a 3-second sample, on its Base checkpoints",
                ),
                "fix": _fact(
                    None,
                    "unverified",
                    "no way to give it a word's sounds was found in its documents",
                    "ask whether it accepts phonemes, or test a respelling",
                ),
                "sell": _fact(True, "sourced", "Apache-2.0, code and weights"),
            },
        },
        {
            "id": "polly",
            "name": "Amazon Polly",
            "short": "Polly",
            "kind": "a hosted service; you send text and receive audio",
            "who": "one company makes the model, hosts it and sells it",
            "caveat": "Nothing to install, and the provider can change voices and prices.",
            "facts": {
                "offline": _fact(False, "sourced", "a web service"),
                "keep": _fact(False, "sourced", "the text is sent to the provider"),
                "nogpu": _fact(True, "sourced", "nothing runs on your side"),
                "wait": _fact(
                    None,
                    "unverified",
                    "not timed: this series makes no paid calls, and the wait depends on your network",
                    "time 20 requests from where your listeners are",
                ),
                "space": _fact(0, "sourced", "nothing to store"),
                "language": {
                    "en": _fact(
                        True,
                        "sourced",
                        "language code en-US in its interface reference",
                    ),
                    "es": _fact(
                        True,
                        "sourced",
                        "language code es-ES in its interface reference",
                    ),
                    "hi": _fact(
                        True,
                        "sourced",
                        "language code hi-IN in its interface reference",
                    ),
                    "ja": _fact(
                        True,
                        "sourced",
                        "language code ja-JP in its interface reference",
                    ),
                    "yo": _fact(
                        False,
                        "sourced",
                        "no Yoruba among the 42 language codes in its interface reference",
                    ),
                },
                "person": _fact(
                    None,
                    "unverified",
                    "a custom voice is offered to approved customers only; nobody here can say whether you would be approved",
                    "apply to the provider",
                ),
                "fix": _fact(
                    True,
                    "sourced",
                    "accepts SSML mark-up and named pronunciation lexicons",
                ),
                "sell": _fact(
                    None,
                    "unverified",
                    "its service terms were not read for this series",
                    "read the service terms for your use",
                ),
            },
        },
        {
            "id": "mms",
            "name": "MMS-TTS, one checkpoint a language",
            "short": "MMS-TTS",
            "kind": "open weights under a research licence; run them yourself",
            "who": "a large lab's research release, in 1,107 languages",
            "caveat": "Trained on readings of religious texts, often by one male speaker a language, by its authors' account.",
            "facts": {
                "offline": _fact(
                    True, "sourced", "each checkpoint can be downloaded; not run here"
                ),
                "keep": _fact(True, "sourced", "runs on a machine you control"),
                "nogpu": _fact(
                    None,
                    "unverified",
                    "not run here",
                    "run one checkpoint on your CPU and time a sentence",
                ),
                "wait": _fact(
                    None,
                    "unverified",
                    "not run here",
                    "time the first sentence on your machine",
                ),
                "space": _fact(
                    145,
                    "sourced",
                    "145 MB for one language's checkpoint, as the model hub lists it",
                ),
                "language": {
                    "en": _fact(
                        True, "sourced", "checkpoint mms-tts-eng is on the model hub"
                    ),
                    "es": _fact(
                        True, "sourced", "checkpoint mms-tts-spa is on the model hub"
                    ),
                    "hi": _fact(
                        True, "sourced", "checkpoint mms-tts-hin is on the model hub"
                    ),
                    "ja": _fact(
                        None,
                        "unverified",
                        "no public checkpoint was found under the name mms-tts-jpn",
                        "search the model hub's list for Japanese",
                    ),
                    "yo": _fact(
                        True,
                        "sourced",
                        "checkpoint mms-tts-yor; a 2026 study found it one of two intelligible Yoruba systems out of four",
                    ),
                },
                "person": _fact(
                    None,
                    "unverified",
                    "one voice a language; no cloning is documented",
                    "read the model card",
                ),
                "fix": _fact(
                    None,
                    "unverified",
                    "no way to give it a word's sounds was checked",
                    "test a respelling of the word",
                ),
                "sell": _fact(
                    False,
                    "sourced",
                    "CC BY-NC 4.0: free to download, closed to commercial use",
                ),
            },
        },
    ]


def workloads() -> list[dict[str, Any]]:
    """Six uses, each with the requirements it starts from and the experiment that follows.

    ``basis`` says where the acceptance criterion comes from: ``documented`` when a
    published study or standard uses that measure, ``hypothesis`` when the threshold is
    this page's own guess.
    """

    def needs(**over: Any) -> dict[str, Any]:
        return {**START_NEEDS, **over}

    return [
        {
            "id": "screen",
            "name": "Screen reader",
            "task": "Read every menu, message and page aloud, at a speed the listener sets, starting the moment a key is pressed.",
            "failure": "A natural voice that starts late, skips a word or blurs when sped up.",
            "criterion": "The listening rate: the fastest speed at which a listener still answers questions about what was said. The 150 ms wait is this page's guess; no published limit was found.",
            "basis": "hypothesis",
            "needs": needs(offline=True, keep=True, nogpu=True, wait=150),
            "next": "Raise the speed until you miss words, in the way the listening-rate study did, and count the words that go missing.",
            "link": "listen",
            "ask": "At a fast listener's speed the sentence lasts little more than a second. Which hurts this listener more: stress on the wrong word, or a word dropped?",
        },
        {
            "id": "narrate",
            "name": "Long-form narration",
            "task": "Read a whole book or a long article in one steady voice.",
            "failure": "A name said two ways in one chapter, or a voice that drifts over an hour.",
            "criterion": "A blind test on whole paragraphs, not single sentences, and a count of the names it gets wrong from a list you write first.",
            "basis": "documented",
            "needs": needs(fix=True, sell=True),
            "next": "Run a blind test on a full page, and check 50 names from the book against the way their owners say them.",
            "link": "both",
            "ask": "A narrator must choose one of the seven readings from the story around the sentence. Over ten hours, which costs more: one wrong stress, or one name said two ways?",
        },
        {
            "id": "dub",
            "name": "Lecture in another language",
            "task": "Give a recorded lecture a spoken track in the students' language, here Hindi.",
            "failure": "Technical terms said wrongly, or speech sped up to fit the picture until nobody can follow it.",
            "criterion": "Scores from listeners who speak the language, for each language separately, and a list of the course's terms that must be said right.",
            "basis": "documented",
            "needs": needs(language="hi", fix=True),
            "next": "Have speakers of the language judge ten sentences that carry the course's terms.",
            "link": "listen",
            "ask": "English marks the meaning of this sentence with stress. What carries that meaning in the students' language, and who can tell you whether the dub kept it?",
        },
        {
            "id": "agent",
            "name": "Phone support agent",
            "task": "Answer a caller in speech, soon enough that the call still feels like a conversation.",
            "failure": "A reply that starts so late that the caller speaks again, or a caller not told the voice is synthetic.",
            "criterion": "The wait before the first audio, at the number of callers you expect at once. The 400 ms budget borrows a telephone planning limit; using it for an agent is this page's guess.",
            "basis": "hypothesis",
            "needs": needs(wait=400, sell=True),
            "next": "Time the wait at your busiest hour's number of callers; the calculator of Part 10 gives that number and the bill.",
            "link": "cost",
            "ask": "The caller hears the sentence after a wait. Which matters more on a phone line: the right stress, or a reply that starts inside the budget?",
        },
        {
            "id": "home",
            "name": "Offline home device",
            "task": "Speak short answers from a small computer in the house, with nothing sent out.",
            "failure": "A long silence before each answer, or a street name that a recording could never say.",
            "criterion": "Seconds of speech made per second of work, on the device itself. The one-second wait and the 500 MB store are this page's guesses.",
            "basis": "hypothesis",
            "needs": needs(offline=True, keep=True, nogpu=True, wait=1000, space=500),
            "next": "Time the first sentence on the device itself, from cold; a laptop's time says little about a small board.",
            "link": "cost",
            "ask": "The device must say the sentence with no help from a network. Which matters more here: that it starts within a second, or how it stresses the words?",
        },
        {
            "id": "asr",
            "name": "Test speech for a recogniser",
            "task": "Make spoken test cases for a speech recogniser from written sentences.",
            "failure": "The recogniser fails on the synthetic voice where it would have passed on a person: a false alarm.",
            "criterion": "The false-alarm rate against people reading the same sentences, and the word error rate on real speech that was held back.",
            "basis": "documented",
            "needs": needs(),
            "next": "Record 20 of the sentences yourself and count the failures that happen only on the synthetic copy.",
            "link": "listen",
            "ask": "To a recogniser the seven readings are the same seven words. Which matters here: the stress, or a failure that only the synthetic voice causes?",
        },
    ]


# --- the filter --------------------------------------------------------------------------------


def fact_for(option: dict[str, Any], key: str, needs: dict[str, Any]) -> dict[str, Any]:
    """The fact that one requirement reads. The language requirement picks one language's cell."""
    facts = option["facts"]
    return facts["language"][needs["language"]] if key == "language" else facts[key]


def active(key: str, needs: dict[str, Any]) -> bool:
    """Is this requirement switched on? A limit of ``None`` is no limit; a language is always set."""
    if key == "language":
        return True
    if key in ("wait", "space"):
        return needs[key] is not None
    return bool(needs[key])


def check(option: dict[str, Any], key: str, needs: dict[str, Any]) -> dict[str, Any]:
    """One requirement against one option: ``pass``, ``fail``, ``unknown`` or ``off``."""
    fact = fact_for(option, key, needs)
    if not active(key, needs):
        state = "off"
    elif fact["v"] is None:
        state = "unknown"
    elif key in ("wait", "space"):
        state = "pass" if fact["v"] <= needs[key] else "fail"
    else:
        state = "pass" if fact["v"] else "fail"
    return {"key": key, "state": state, "how": fact["how"]}


def judge(option: dict[str, Any], needs: dict[str, Any]) -> dict[str, Any]:
    """An option's verdict: one failure excludes; else one unknown blocks; else it matches."""
    checks = [check(option, c["key"], needs) for c in CONSTRAINTS]
    states = [c["state"] for c in checks]
    verdict = (
        "excluded"
        if "fail" in states
        else "unverified"
        if "unknown" in states
        else "match"
    )
    measured = sum(c["state"] == "pass" and c["how"] == "measured" for c in checks)
    return {
        "id": option["id"],
        "verdict": verdict,
        "checks": checks,
        "measured": measured,
    }


_RANK = {"match": 0, "unverified": 1, "excluded": 2}


def explore(
    needs: dict[str, Any],
    order: str = "listed",
    table: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Judge every option, then order them: matches, then unverified, then excluded.

    ``order`` is a soft preference. It reorders inside each group and excludes nothing.
    A value that is unverified sorts last; ties keep the listed order.
    """
    table = options() if table is None else table
    rows = [judge(o, needs) for o in table]
    by_id = {o["id"]: o for o in table}

    def soft(row: dict[str, Any]) -> float:
        if order == "evidence":
            return -row["measured"]
        if order in ("space", "wait"):
            v = by_id[row["id"]]["facts"][order]["v"]
            return float("inf") if v is None else float(v)
        return 0.0

    listed = {o["id"]: k for k, o in enumerate(table)}
    rows.sort(key=lambda r: (_RANK[r["verdict"]], soft(r), listed[r["id"]]))
    counts = {v: sum(r["verdict"] == v for r in rows) for v in _RANK}
    return {
        "rows": rows,
        "counts": counts,
        "on": sum(active(c["key"], needs) for c in CONSTRAINTS),
    }


def fit_data() -> dict[str, Any]:
    """Everything the lab needs, as one JSON-ready value."""
    return {
        "readOn": READ_ON,
        "machine": MACHINE,
        "languages": LANGUAGES,
        "constraints": CONSTRAINTS,
        "orders": ORDERS,
        "start": START_NEEDS,
        "options": options(),
        "workloads": workloads(),
    }


def write_fitdata() -> None:
    """Write ``widgets/fitdata.js`` for the lab of Part 11."""
    text = (
        "// Written by hmspeak.fit.write_fitdata(): do not edit by hand.\n"
        "// A small table of ways to make speech. Each fact says how it is known: measured on\n"
        "// this series' machine, sourced from the owner's documents, or unverified (v is null).\n"
        "export const FIT = "
        + json.dumps(fit_data(), indent=1, ensure_ascii=False)
        + ";\n"
    )
    (paths.WIDGETS / "fitdata.js").write_text(text, encoding="utf-8")
    print("wrote widgets/fitdata.js")


if __name__ == "__main__":
    write_fitdata()
