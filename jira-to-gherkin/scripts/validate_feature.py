#!/usr/bin/env python3
"""Validate Gherkin .feature files for common quality issues."""

from __future__ import annotations

import re
import sys
from pathlib import Path

STEP_KEYWORDS = ("Given", "When", "Then", "And", "But", "*")
STEP_RE = re.compile(
    r"^\s*(Given|When|Then|And|But|\*)\s+(.+)$", re.IGNORECASE
)
FEATURE_RE = re.compile(r"^\s*Feature:\s*(.+)$", re.IGNORECASE)
SCENARIO_RE = re.compile(
    r"^\s*(Scenario|Scenario Outline):\s*(.+)$", re.IGNORECASE
)


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    features = 0
    scenarios = 0
    in_scenario = False
    when_count = 0
    last_keyword: str | None = None

    for i, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if FEATURE_RE.match(line):
            features += 1
            continue

        scenario_match = SCENARIO_RE.match(line)
        if scenario_match:
            scenarios += 1
            in_scenario = True
            when_count = 0
            last_keyword = None
            continue

        step_match = STEP_RE.match(line)
        if not step_match:
            if in_scenario and stripped.startswith("|"):
                continue  # Examples table row
            if stripped.startswith("Examples:"):
                continue
            errors.append(f"Line {i}: unrecognized content (expected step keyword): {stripped[:60]}")
            continue

        keyword = step_match.group(1).capitalize()
        if keyword == "*":
            keyword = "*"
        step_text = step_match.group(2).strip()

        if keyword == "When":
            when_count += 1
            if when_count > 1:
                errors.append(f"Line {i}: multiple When steps in one scenario (use And for follow-up actions)")

        effective = keyword
        if keyword in ("And", "But") and last_keyword:
            if last_keyword == "Given":
                effective = "Given"
            elif last_keyword in ("When", "And") and last_keyword != "Then":
                effective = "When"
            elif last_keyword in ("Then", "And") and last_keyword != "Given" and last_keyword != "When":
                effective = "Then"
            else:
                effective = last_keyword

        if effective == "Then" and re.search(r"\band\b", step_text, re.IGNORECASE):
            # Heuristic: "and" joining clauses (not "and/or" or product names)
            parts = re.split(r"\band\b", step_text, flags=re.IGNORECASE)
            if len(parts) > 1 and all(p.strip() for p in parts):
                errors.append(
                    f"Line {i}: compound Then/And assertion — split into two steps: {step_text[:80]}"
                )

        if keyword not in ("And", "But"):
            last_keyword = keyword

    if features == 0:
        errors.append("No Feature: line found")
    if scenarios == 0:
        errors.append("No Scenario: or Scenario Outline: found")

    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate_feature.py <file.feature> [more.feature ...]", file=sys.stderr)
        return 2

    exit_code = 0
    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.exists():
            print(f"ERROR: {path}: file not found", file=sys.stderr)
            exit_code = 1
            continue
        errors = validate(path)
        if errors:
            print(f"FAIL: {path}")
            for err in errors:
                print(f"  - {err}")
            exit_code = 1
        else:
            print(f"OK: {path}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
