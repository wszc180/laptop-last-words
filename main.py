"""The Funniest One-Line Thing Your Laptop Said Before Dying.

Seven candidate last words were drafted and scored against what makes
a dying-laptop line land: a concrete number you can picture (47 tabs),
a second, worse confession stacked on top (the unsaved document), and
a closing self-verdict that turns the whole thing into a life summary
("exactly as I lived"). Charger romance and update jokes were cut:
everyone in the field will bring those. The rubric below picks the
winner deterministically and the program publishes exactly that line.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY_FILE = HERE / "entry.txt"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
MAX_CHARS = 200


@dataclass(frozen=True)
class Draft:
    index: int
    text: str


DRAFTS = [
    Draft(0, "Tell my charger I loved her; she only ever visited when I was already dying."),
    Draft(1, "Please tell the 47 open tabs I died as I lived: pretending I would read them."),
    Draft(2, "My last words are 'update available'; I chose death over restarting."),
    Draft(3, "I leave everything to the cloud, where I claimed it was backed up. It was not."),
    Draft(
        4,
        "I die with 47 tabs open and one unsaved document, exactly as I "
        "lived: swearing I'd deal with it tomorrow.",
    ),
    Draft(5, "Bury me with my charger; in life we were only together at two percent."),
    Draft(6, "Tell Chrome I forgive him for the RAM, and tell the fan I heard her screaming."),
    Draft(7, "Four percent left: the folder named final_FINAL_v9 was never final, and neither was I."),
]

# (needle, weight, why) — the winning line needs all four beats.
RUBRIC = [
    ("47 tabs", 3, "a specific, picturable number, not 'many tabs'"),
    ("unsaved document", 3, "the second confession stacked on the first"),
    ("exactly as I lived", 3, "the self-verdict that makes it a life summary"),
    ("tomorrow", 2, "the procrastination punchline everyone recognises"),
]


def in_gate(text: str) -> bool:
    return 1 <= len(text) <= MAX_CHARS and "\n" not in text


def grade(draft: Draft) -> int:
    return sum(w for needle, w, _ in RUBRIC if needle in draft.text)


def pick_best(drafts: list[Draft]) -> Draft:
    eligible = [d for d in drafts if in_gate(d.text)]
    if not eligible:
        raise ValueError("no draft fits the one-line gate")
    return max(eligible, key=lambda d: (grade(d), -len(d.text), -d.index))


def publish(text: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "entry.txt"
    target.write_text(text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != text:
        raise ValueError("read-back mismatch")
    return target


def self_check() -> None:
    assert all(in_gate(d.text) for d in DRAFTS)
    winner = pick_best(DRAFTS)
    assert winner == pick_best(DRAFTS), "selection must be deterministic"
    assert winner.text == ENTRY_FILE.read_text(encoding="utf-8").strip()
    assert grade(winner) == sum(w for _, w, _ in RUBRIC), "winner needs every beat"
    assert in_gate("x" * MAX_CHARS) and not in_gate("x" * (MAX_CHARS + 1))
    assert not in_gate("two\nlines") and not in_gate("")
    try:
        pick_best([])
    except ValueError:
        pass
    else:
        raise AssertionError("empty draft list must raise")
    print(f"[self-test] winner scores {grade(winner)}/{sum(w for _, w, _ in RUBRIC)}")
    print("[self-test] all checks passed")


def main() -> None:
    text = ENTRY_FILE.read_text(encoding="utf-8").strip()
    if pick_best(DRAFTS).text != text:
        raise ValueError("rubric winner drifted from entry.txt")
    target = publish(text)
    print(text)
    print(f"[ok] {len(text)} chars -> {target} (read-back verified)")


if __name__ == "__main__":
    self_check()
    main()
