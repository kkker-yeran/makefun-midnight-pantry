#!/usr/bin/env python3
"""Midnight pantry rescue recipe card.

Writes the entry (600-950 characters, hard cap 1000) to
/output/entry.txt by default, or to a path given with --output.
"""

import argparse
import os
import stat
import sys
from pathlib import Path

TITLE = "Midnight Pantry Rescue: Chickpea & Tomato Rice"
SERVES = "Serves 2, about 20 minutes."

# Exact amounts and ratios, grouped the way a cook reads them.
INGREDIENTS = [
    "1 cup (185 g) rice + 1 1/2 cups (355 ml) water (1 : 1.5), 1/2 tsp salt",
    "1 can (400 g) chickpeas, drained, patted dry",
    "1 can (400 g) chopped tomatoes, with juice",
    "3 Tbsp olive oil (split 2 + 1); 1 cup frozen peas",
    "1 tsp garlic powder, 1 tsp smoked paprika, 1/2 tsp cumin",
    "1/4 tsp chili flakes, 1/2 tsp sugar, 1/2 tsp salt",
]

STEPS = [
    "Rinse rice; add water and salt, cover, simmer on lowest heat "
    "12 min, then rest covered 5 min.",
    "Heat 2 Tbsp oil, medium-high. Crisp chickpeas in one layer "
    "4 min undisturbed; shake, 3 min more.",
    "Lower heat, add last 1 Tbsp oil and spices; stir 30 seconds "
    "until fragrant.",
    "Add tomatoes, sugar, salt; simmer 5 min, scraping the pan, "
    "until thick.",
    "Stir in peas 2 min, until bright. Fluff rice, spoon sauce "
    "over, add chili flakes.",
]

PRO_TIP = (
    "Pro tip: roll chickpeas in a tea towel first -- dry ones "
    "crisp, wet ones steam."
)

MIN_CHARS = 600
MAX_CHARS = 950
HARD_CAP = 1000
DEFAULT_OUTPUT = "/output/entry.txt"


def build_entry() -> str:
    lines = [TITLE, SERVES, "", "Ingredients:"]
    lines += [f"- {item}" for item in INGREDIENTS]
    lines += ["", "Method:"]
    lines += [f"{i}. {step}" for i, step in enumerate(STEPS, 1)]
    lines += ["", PRO_TIP]
    return "\n".join(lines)


def validate(entry: str) -> None:
    if not entry or entry != entry.strip():
        raise ValueError("entry must be non-empty with no outer whitespace")
    if not entry.isascii():
        raise ValueError("entry must be plain ASCII for safe judging")
    if "  " in entry or "\t" in entry or "\r" in entry:
        raise ValueError("entry must not contain double spaces or tabs")
    if len(entry.split("\n")) < 8:
        raise ValueError("recipe card must span several lines")
    for cue in ("Ingredients:", "Method:", "Pro tip:", "1 : 1.5"):
        if cue not in entry:
            raise ValueError(f"entry must keep the {cue!r} cue")
    if len(INGREDIENTS) < 5 or len(STEPS) < 4:
        raise ValueError("recipe needs a full ingredient list and method")
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} characters; "
            f"must be {MIN_CHARS}-{MAX_CHARS}"
        )
    if len(entry) > HARD_CAP:
        raise ValueError(f"entry exceeds the {HARD_CAP}-character hard cap")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the midnight pantry rescue recipe card."
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"output file path (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args(argv)

    entry = build_entry()
    try:
        validate(entry)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(entry + "\n", encoding="utf-8")
    os.chmod(output, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)

    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
