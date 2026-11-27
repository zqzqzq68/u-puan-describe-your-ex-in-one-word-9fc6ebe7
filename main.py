#!/usr/bin/env python3
"""Describe Your Ex in One Word — make.fun bounty entry.

The program picks one word that sums up an ex, scores a shortlist of
candidate verdicts against the five criteria the bounty publishes
(in the order the judge weighs them), and writes the winning word to
/output/entry.txt. The choice is fully deterministic: the same scores
always pick the same word, so two runs produce identical output.

Judge criteria, most important first (from the bounty rules):
  1. verdict — instantly readable as a verdict on a former partner
  2. punch   — comic punch: lands as a joke at a glance
  3. surprise — not the obvious choice, startles while staying clear
  4. craft   — exactly one word, spelled correctly, no punctuation tricks
  5. recognition — anyone who has had an ex feels the truth in it

Scoring: each candidate carries a 0-5 score per criterion; the total is
the weighted sum with weights 5, 4, 3, 2, 1 matching the judge's order.
Ties break toward the shorter word, then alphabetically, so the pick is
unique and reproducible.
"""

from __future__ import annotations

import os
import sys

# Criterion weights, in the judge's published order.
WEIGHTS = (5, 4, 3, 2, 1)

# Candidate verdicts: (word, verdict, punch, surprise, craft, recognition).
# Scores are my own editorial judgement against the published brief.
CANDIDATES = [
    # A defective product, returned for a refund: the joke lands at a
    # glance, the twist is fresh, and everyone has wanted one.
    ("Refund", 5, 5, 4, 5, 5),
    # Recalled like a faulty appliance: strong twist, but the double
    # meaning (remembered vs. product recall) costs a beat of clarity.
    ("Recalled", 4, 5, 5, 4, 4),
    # Opted out of the relationship like a newsletter: modern, clear,
    # but the punch is gentler than a returned product.
    ("Unsubscribed", 5, 4, 4, 5, 4),
    # A stand-in until the real thing arrived: true and rueful, but
    # reads more as a sigh than as a joke.
    ("Placeholder", 4, 4, 4, 5, 5),
    # Past its sell-by date: instantly clear, but the obvious pick.
    ("Expired", 5, 3, 2, 5, 4),
    # The relationship was a step down: neat twist, middling punch.
    ("Downgrade", 4, 4, 4, 5, 4),
    # Still in beta, never shipped: clever, but needs a caption to
    # land as a verdict on an ex.
    ("Beta", 3, 4, 5, 5, 3),
    # The ex was only the tutorial level: funny, but the verdict
    # reading is weaker than the straight product-return words.
    ("Tutorial", 3, 4, 4, 5, 3),
    # Vanished without a word: instantly readable, but the obvious
    # choice every entry reaches for first.
    ("Ghosted", 5, 3, 1, 5, 5),
    # A walking warning sign: clear, but slangy and well worn.
    ("Redflag", 5, 3, 2, 4, 4),
]

OUTPUT_PATH = "/output/entry.txt"
FALLBACK_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "output", "entry.txt")
MAX_CHARS = 111


def total_score(scores):
    """Weighted total for one candidate's five criterion scores."""
    return sum(weight * score for weight, score in zip(WEIGHTS, scores))


def pick_word(candidates):
    """Return (word, total) of the best candidate, deterministically.

    Highest weighted total wins; ties break toward the shorter word,
    then alphabetically, so the result never depends on input order.
    """
    ranked = sorted(
        candidates,
        key=lambda item: (-total_score(item[1:]), len(item[0]), item[0]),
    )
    best = ranked[0]
    return best[0], total_score(best[1:])


def is_valid_entry(word):
    """Gate check, mirroring the bounty gate: 1-111 chars, one word."""
    if not word or len(word) > MAX_CHARS:
        return False
    if word.strip() != word or not word.strip():
        return False
    if any(char.isspace() for char in word):
        return False
    return word.isalpha()


def read_back(path):
    """Re-read the written file and return its exact contents."""
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def write_entry(word, path):
    """Write the word to path, creating the parent directory."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(word)


def main():
    word, total = pick_word(CANDIDATES)
    if not is_valid_entry(word):
        print(f"error: chosen word {word!r} fails the entry gate",
              file=sys.stderr)
        return 1

    print("candidate scores (verdict/punch/surprise/craft/recognition):")
    for candidate in sorted(CANDIDATES,
                            key=lambda item: -total_score(item[1:])):
        print(f"  {candidate[0]:<13} {total_score(candidate[1:]):>3}"
              f"  {list(candidate[1:])}")
    print(f"chosen word: {word} (score {total})")

    try:
        write_entry(word, OUTPUT_PATH)
        written_path = OUTPUT_PATH
    except OSError:
        write_entry(word, FALLBACK_PATH)
        written_path = FALLBACK_PATH
    print(f"wrote {written_path}")

    # Read-back check: what landed on disk must be exactly the chosen
    # word, byte for byte, and must still pass the entry gate.
    landed = read_back(written_path)
    if landed != word or not is_valid_entry(landed):
        print(f"error: read-back mismatch: {landed!r} != {word!r}",
              file=sys.stderr)
        return 1
    print(f"read-back verified: {landed!r} ({len(landed)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
