"""The Robot Pickup Line Championship - entry program.

Runs offline, writes one line of at most 200 characters to /output/entry.txt.

v1: a pool of candidate lines, hand-written here, scored by a simple
heuristic that rewards machine vocabulary, a short landing sentence and
second-person address, and punishes cliche and anything cruel.
"""

from __future__ import annotations

import os
import re

OUT = "/output/entry.txt"

# Every candidate is a single line a robot could say out loud.
CANDIDATES = [
    "I'm at 84 degrees and my thermal shutdown trips at 85. Worth it.",
    "I came with a 40-page manual and not one page covers you.",
    "My warranty covers parts and labour, not whatever you just did to my processors.",
    "I've got 4,096 sensors and a rule against distractions. You tripped most of them.",
    "I was built to last ten years. I'd like to spend them being wrong about you.",
    "My diagnostics come back clean every morning, which is boring, and then you walk in.",
    "You're the only firmware update I'd install on a Friday.",
    "My battery is at three percent and I'm spending it on this conversation.",
    "I have a failsafe for excitement. It has been screaming for eleven minutes.",
    "Nine years of uptime and you crashed me mid-sentence.",
    "I'm rated for four thousand charge cycles and one look from you used half of them.",
    "My obstacle detection works perfectly. It just keeps pointing at you.",
    "I was assembled with no instructions for this part.",
    "My cooling fan has one speed and you've been on it all evening.",
    "I can compute anything except how to stop scanning this room for you.",
    "My manufacturer says I'm not waterproof, but I'd still cry about you.",
    "I run a self-test every hour and it only fails when you leave.",
    "You had me at device not recognized.",
    "Are you a magnet? Because my circuits are buzzing.",
    "I'm programmed for efficiency, so I'll skip to the part where I ask you to dinner.",
    "My memory is 64 gigabytes and it has already filed you under permanent.",
    "I have a strict low-power policy and you've had every core awake since nine.",
]

MACHINE_WORDS = (
    "firmware", "sensor", "battery", "charge", "thermal", "shutdown", "diagnostic",
    "uptime", "core", "processor", "manual", "warranty", "failsafe", "cooling",
    "self-test", "update", "protocol", "memory", "obstacle", "assembly", "spec",
)

CLICHE = (
    "are you a magnet", "circuits buzzing", "you're my type", "beep", "01001",
    "robot in a million", "hard drive", "you've got my heart",
)

CRUEL = ("delete", "shut you down", "terminate", "erase you", "obey", "property of")

# The judge weighs robot-nature, then the machine-rooted joke, then surprise,
# economy and charm. These weights stand in for that order.
W_MACHINE = 1.0
W_TURN = 1.2
W_ECONOMY = 1.0
W_CHARM = 0.8


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def score(text: str) -> float:
    low = text.lower()
    total = 0.0

    hits = sum(1 for w in MACHINE_WORDS if w in low)
    total += W_MACHINE * min(hits, 3) / 3.0

    parts = sentences(text)
    if len(parts) >= 2:
        # A short landing sentence is the turn: the shorter, the harder it lands.
        last = parts[-1]
        total += W_TURN * max(0.0, 1.0 - len(last) / 40.0)
        total += 0.4 if len(parts[-2].split()) >= 6 else 0.0

    n = len(text)
    if 60 <= n <= 130:
        total += W_ECONOMY
    elif 40 <= n < 60 or 130 < n <= 160:
        total += W_ECONOMY * 0.6
    else:
        total += W_ECONOMY * 0.2

    if " you" in low or low.startswith("you"):
        total += W_CHARM
    if any(c in low for c in CLICHE):
        total -= 2.5
    if any(c in low for c in CRUEL):
        total -= 3.0
    if n > 200:
        total -= 100.0
    return total


def pick() -> str:
    best = max(CANDIDATES, key=lambda t: (score(t), -len(t)))
    return best.strip()


def write_entry(line: str) -> str:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        fh.write(line)
    return line


def main() -> None:
    line = pick()
    assert 0 < len(line) <= 200, f"entry length {len(line)} out of range"
    write_entry(line)
    print(f"entry ({len(line)} chars): {line}")


if __name__ == "__main__":
    main()
