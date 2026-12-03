#!/usr/bin/env python3
"""The End Is Nigh: Funniest Doomsday Prediction — entry generator.

Writes a single funny doomsday prediction to /output/entry.txt
(the harness also accepts a local ./output/entry.txt when run
outside the sandbox).

Rules (from the kit):
  * entry.txt must be UTF-8 text of 1 to 200 characters, not only whitespace
  * one line naming the day the world ends + a short funny reason
  * judge brief: a real date and a funny reason first; the joke must
    land and surprise instead of reaching for the obvious pun; the day
    and the reason must read as one idea; a fresh scenario no other
    prediction would think of; one tight readable line

Tie-breaks favour the smaller text, so the winner is kept short.
"""

import os
import re

# A prediction must commit to a concrete day: the judge's first test is
# a real date, so the picked line has to name a four-digit year.
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")

# Candidates: each a single line, a dated prediction with a funny reason.
# No asteroid, robot uprising, zombie, 2012/Mayan, free-trial or warranty
# material — the field will be full of it.
CANDIDATES = [
    # April Fools' Day: the one day nobody would believe the world
    # was really ending — date and joke are the same idea.
    "1 April 2031 — the world ends on April Fools' Day, and humanity's "
    "last words are 'nice try'.",
    # Pi Day: mathematicians reach the end of pi and find a typo.
    "14 March 2089 — the world ends on Pi Day, when the mathematicians "
    "reach the end of pi and find a typo.",
    # Leap day: the calendar collects the borrowed day, with interest.
    "29 February 2048 — the world ends on leap day, when the calendar "
    "collects the extra day and bills us for twelve years of borrowed time.",
    # Y2038: the real 32-bit rollover, 03:14:07 UTC on 19 January 2038.
    "19 January 2038 — the world ends at 03:14:07, when every 32-bit "
    "clock rolls over and the universe reboots into 1901.",
    # Halloween: Death answers the door.
    "31 October 2031 — the world ends on Halloween, when the "
    "trick-or-treaters knock on Death's door and he hands out the good candy.",
    # Christmas: the reindeer union walks out.
    "25 December 2033 — the world ends on Christmas Day, when the "
    "reindeer union finally goes on strike and Santa files for overtime.",
    # Groundhog Day: six more weeks of apocalypse.
    "2 February 2030 — the world ends on Groundhog Day, when the "
    "groundhog sees its shadow and predicts six more weeks of apocalypse.",
    # A date that never existed — risky: the gate wants a real day.
    "30 February 2033 — the world ends on a date that never existed, "
    "because the calendar deleted it to save space.",
]

# Premises the field will overuse — never pick one.
BANNED_PREMISES = (
    "asteroid", "meteor", "robot", "ai uprising", "zombie", "2012",
    "mayan", "free trial", "free-trial", "warranty", "climate",
    "nuclear", "black hole",
)

# Date phrases that make the day itself part of the joke (judge brief 3).
DATE_FIT = (
    "april fools", "pi day", "leap day", "groundhog day",
    "halloween", "christmas day", "03:14:07",
)

# Premise freshness: how unlikely the rest of the field is to use this
# premise (judge brief, point 4). Higher = more original.
FRESHNESS = {
    "nice try": 14.0,        # the apocalypse dismissed as a prank —
    # the date and the joke are one idea
    "find a typo": 13.0,     # a typo at the end of pi
    "borrowed time": 12.0,   # the calendar collects its leap days
    "reboots into 1901": 11.0,  # the real Y2038 rollover, exact second
    "good candy": 11.0,      # Death hands out the good candy
    "files for overtime": 10.0,  # Santa's labour dispute
    "six more weeks": 11.0,  # the groundhog predicts more apocalypse
    "deleted it": 8.0,       # a date that never existed — but the gate
    # wants a real day, so this one is penalised below
}


def score(line: str) -> float:
    """Score a candidate against the judge brief (higher is better)."""
    text = line.lower()
    if any(word in text for word in BANNED_PREMISES):
        return -100.0
    points = 0.0
    # Tightness: the brief rewards a short punchy line, and the tie-break
    # goes to the smaller text — aim near 90 chars.
    points += max(0.0, 30.0 - abs(len(line) - 90) * 0.25)
    # The day must be part of the joke, not bolted on.
    points += 6.0 * sum(1 for phrase in DATE_FIT if phrase in text)
    # Fresh premise the field is unlikely to use.
    points += sum(v for k, v in FRESHNESS.items() if k in text)
    # A punchline that lands late in the line.
    last = line.rstrip(".").split()[-1].lower().strip("'\"")
    points += 8.0 if last in (
        "try", "typo", "time", "1901", "candy", "overtime",
        "apocalypse", "space") else 0.0
    # A date that does not exist fails the brief's first test.
    if "30 february" in text:
        points -= 15.0
    return points


def pick() -> str:
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    for line in ranked:
        print(f"  {score(line):6.1f}  {line}")
    return ranked[0]


def main() -> None:
    line = pick()
    assert 1 <= len(line) <= 200, f"line is {len(line)} chars, must be 1-200"
    assert "\n" not in line, "entry must be a single line"
    assert YEAR_RE.search(line), "entry must name a concrete year"
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line)  # no trailing newline: the gate counts characters
    print(f"Wrote {len(line)} chars to {path}")
    print(line)


if __name__ == "__main__":
    main()
