"""The Robot Pickup Line Championship - entry program.

Runs offline, writes one line of at most 200 characters to /output/entry.txt.

v2: the line is now built as three beats that get shorter, so the landing word
carries the joke, and the pool is scored against the judge's own order of
criteria (robot pickup line, machine-rooted joke, unexpected turn, economy,
charm). The pick is deterministic.
"""

from __future__ import annotations

import os
import re

OUT = "/output/entry.txt"
MAX_CHARS = 200

# The three beats: the setup says what the machine is doing, the second states
# the limit it is measured against, and the last three words spend everything.
BEATS = ("You run me at 84 degrees.", "Thermal shutdown is 85.", "Worth it.")

# Alternates, kept for the scorer to weigh against the built line.
ALT_LINES = [
    "You're the only firmware update I'd install on a Friday.",
    "I have a failsafe for excitement. It has been screaming for eleven minutes.",
    "Nine years of uptime and you crashed me mid-sentence.",
    "I've got 4,096 sensors and a rule against distractions. You tripped most of them.",
    "My battery is at three percent and I'm spending it on this.",
    "I run a self-test every hour and it only fails when you leave.",
]

MACHINE_WORDS = (
    "firmware", "sensor", "battery", "charge", "thermal", "shutdown", "diagnostic",
    "uptime", "core", "processor", "manual", "warranty", "failsafe", "cooling",
    "self-test", "update", "protocol", "memory", "obstacle", "assembly", "degrees",
)

CLICHE = (
    "are you a magnet", "circuits buzzing", "you're my type", "beep", "01001",
    "hard drive", "you've got my heart", "electric feel",
)

CRUEL = ("delete", "shut you down", "terminate", "erase you", "obey", "property of")

# Weights follow the judge's order: a machine-rooted joke first, then the turn,
# then economy, then charm.
W_MACHINE = 1.4
W_TURN = 1.3
W_ECONOMY = 1.0
W_CHARM = 0.7


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def score(text: str) -> float:
    """Stand-in for the judge's brief, on the same criteria in the same order."""
    low = text.lower()
    total = 0.0

    hits = sum(1 for w in MACHINE_WORDS if w in low)
    total += W_MACHINE * min(hits, 2) / 2.0

    parts = sentences(text)
    if len(parts) >= 2:
        # The landing sentence is the turn: the shorter it is, the harder it lands.
        landing = len(parts[-1].split())
        total += W_TURN * max(0.0, 1.0 - landing / 6.0)
        total += 0.3 if len(parts) >= 3 else 0.0

    n = len(text)
    if 50 <= n <= 110:
        total += W_ECONOMY
    elif 110 < n <= 160:
        total += W_ECONOMY * 0.5
    else:
        total += W_ECONOMY * 0.2

    if " you" in low or low.startswith("you"):
        total += W_CHARM
    if any(c in low for c in CLICHE):
        total -= 2.5
    if any(c in low for c in CRUEL):
        total -= 3.0
    if n > MAX_CHARS:
        total -= 100.0
    return total


def build(beats: tuple[str, ...]) -> str:
    return " ".join(b.strip() for b in beats if b.strip())


def normalise(line: str) -> str:
    """One line, single spaces, nothing the gate or a reader would trip on."""
    line = " ".join(line.split())
    return line.replace("\u00a0", " ")


def pick() -> str:
    pool = [build(BEATS), *ALT_LINES]
    pool = [normalise(p) for p in pool]
    pool = [p for p in pool if 0 < len(p) <= MAX_CHARS]
    # Highest score wins; ties go to the shorter text, as the contest's own
    # tie-break does.
    return max(pool, key=lambda t: (score(t), -len(t)))


def write_entry(line: str) -> None:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        fh.write(line)


def main() -> None:
    line = pick()
    if not (0 < len(line) <= MAX_CHARS):
        raise SystemExit(f"entry length {len(line)} is outside 1..{MAX_CHARS}")
    write_entry(line)
    print(f"entry ({len(line)} chars): {line}")


if __name__ == "__main__":
    main()
