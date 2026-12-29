#!/usr/bin/env python3
"""Lint a GIS explainer script before production.

Checks the failure modes that kill short-form retention and credibility:
missing hook, runtime overrun, too many numbers, unsourced figures,
and lecture-style endings.

Usage: python3 check_script.py script.md
Exit code 0 = pass, 1 = warnings found.
"""

import re
import sys

WORDS_PER_SECOND = 2.6  # energetic short-form narration
MAX_SECONDS = 90
MAX_NUMBERS = 2


def main(path: str) -> int:
    text = open(path, encoding="utf-8").read()
    narration = re.findall(r'Narration:\s*"([^"]+)"', text)
    if not narration:
        # Fall back to treating the whole file as narration text.
        narration = [text]
    joined = " ".join(narration)
    words = len(joined.split())
    seconds = words / WORDS_PER_SECOND

    warnings = []

    first = narration[0] if narration else ""
    if len(first.split()) > 14:
        warnings.append(
            f"Hook is {len(first.split())} words; keep the first line under "
            "14 words so it lands in 3 seconds."
        )
    if seconds > MAX_SECONDS:
        warnings.append(
            f"Estimated runtime {seconds:.0f}s exceeds {MAX_SECONDS}s "
            f"({words} narration words). Cut beats, not pauses."
        )

    numbers = re.findall(r"\d+(?:\.\d+)?\s*(?:x|%|km|m|million|billion)?", joined)
    if len(numbers) > MAX_NUMBERS:
        warnings.append(
            f"{len(numbers)} numbers in narration; keep at most "
            f"{MAX_NUMBERS}, both sourced. Prefer ratios."
        )
    if numbers and "source" not in text.lower():
        warnings.append(
            "Script uses numbers but has no sources section. "
            "Add one or cut the figures."
        )

    if narration and not narration[-1].strip().endswith("?"):
        warnings.append(
            "Last narration line is not a question. End on the comment "
            "question, not a summary."
        )

    print(f"Narration words: {words}  Estimated runtime: {seconds:.0f}s")
    if warnings:
        for w in warnings:
            print(f"WARN: {w}")
        return 1
    print("OK: script passes hook, runtime, number, and ending checks.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
