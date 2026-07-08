"""Validate the canyonbench-data repository.

Checks, in order:

1. every JSON and JSONL file parses;
2. every model response row names its model, view and prompt, has a boolean
   ``format_failure``, and, unless it is a format failure, a legal answer and a confidence in
   [0, 100];
3. every audited image is in the key, exists on disk, and has exactly one answer from each of
   the two auditors;
4. every flight frame matches its SHA-256 and has exactly one telemetry row;
5. every JSON Schema parses and describes an object;
6. no text file contains an absolute local path or an email address.

Checks for parts of the repository that are absent are skipped. Uses only the Python standard
library. Exits with status 1 and a list of problems if any
check fails.

Usage:
    python scripts/validate.py [REPO_ROOT]
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ANSWERS = {"yes", "no", "abstain"}
TEXT_SUFFIXES = {".json", ".jsonl", ".csv", ".md", ".yaml", ".yml", ".py", ".txt", ".sha256"}
ABSOLUTE_PATH = re.compile(r"(?<![\w.])(/Users/|/home/|/scratch/|/lambda/|[A-Z]:\\\\)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def check_json(root: Path, problems: list[str]) -> int:
    count = 0
    for path in sorted(root.rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append(f"{path.relative_to(root)}: invalid JSON ({error})")
        count += 1
    for path in sorted(root.rglob("*.jsonl")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                json.loads(line)
            except ValueError as error:
                problems.append(f"{path.relative_to(root)}:{number}: invalid JSON line ({error})")
        count += 1
    return count


def check_predictions(root: Path, problems: list[str]) -> int:
    rows = 0
    predictions = root / "followup" / "predictions"
    if not predictions.is_dir():
        return 0
    for path in sorted(predictions.rglob("*.jsonl")):
        rel = path.relative_to(root)
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            rows += 1
            where = f"{rel}:{number}"
            for field in ("model", "site_id", "view_id", "prompt_id", "format_failure"):
                if field not in row:
                    problems.append(f"{where}: missing '{field}'")
            if not isinstance(row.get("format_failure"), bool):
                problems.append(f"{where}: format_failure is not a boolean")
                continue
            if row["format_failure"]:
                continue
            if row.get("answer") not in ANSWERS:
                problems.append(f"{where}: answer {row.get('answer')!r} is not yes/no/abstain")
            confidence = row.get("confidence")
            if not isinstance(confidence, int | float) or not 0 <= confidence <= 100:
                problems.append(f"{where}: confidence {confidence!r} is not in [0, 100]")
    return rows


def check_audit(root: Path, problems: list[str]) -> int:
    audit = root / "audit"
    if not (audit / "key.csv").is_file():
        return 0
    with (audit / "key.csv").open(newline="", encoding="utf-8") as handle:
        key = [row["image_id"] for row in csv.DictReader(handle)]
    if len(key) != len(set(key)):
        problems.append("audit/key.csv: duplicate image IDs")
    images = {path.stem for path in (audit / "images").iterdir() if path.is_file()}
    for image_id in sorted(set(key) - images):
        problems.append(f"audit: {image_id} is in the key but has no image")
    for image_id in sorted(images - set(key)):
        problems.append(f"audit: images/{image_id} is not in the key")
    with (audit / "responses.csv").open(newline="", encoding="utf-8") as handle:
        answers = Counter((row["image_id"], row["auditor"]) for row in csv.DictReader(handle))
    for image_id in key:
        for auditor in ("1", "2"):
            count = answers[(image_id, auditor)]
            if count != 1:
                problems.append(f"audit: {image_id} has {count} answers from auditor {auditor}")
    return len(key)


def check_flight(root: Path, problems: list[str]) -> int:
    flight = root / "flight"
    if not (flight / "checksums.sha256").is_file():
        return 0
    expected: dict[str, str] = {}
    for line in (flight / "checksums.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        expected[name.strip()] = digest
    frames = sorted((flight / "frames").glob("*.jpg"))
    for frame in frames:
        name = f"frames/{frame.name}"
        digest = hashlib.sha256(frame.read_bytes()).hexdigest()
        if expected.get(name) != digest:
            problems.append(f"flight/{name}: checksum mismatch or missing")
    with (flight / "frames.csv").open(newline="", encoding="utf-8") as handle:
        telemetry = Counter(row["image"] for row in csv.DictReader(handle))
    on_disk = {frame.name for frame in frames}
    for name in sorted(on_disk ^ set(telemetry)):
        problems.append(f"flight: {name} is not in both frames/ and frames.csv")
    for name, count in telemetry.items():
        if count != 1:
            problems.append(f"flight/frames.csv: {name} appears {count} times")
    return len(frames)


def check_schemas(root: Path, problems: list[str]) -> int:
    schemas = sorted((root / "schemas").glob("*.schema.json"))
    for path in schemas:
        schema = json.loads(path.read_text(encoding="utf-8"))
        if schema.get("type") != "object" or "properties" not in schema:
            problems.append(f"schemas/{path.name}: not an object schema")
    return len(schemas)


def check_privacy(root: Path, problems: list[str]) -> int:
    scanned = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES or ".git" in path.parts:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue  # this file spells out the patterns it searches for
        text = path.read_text(encoding="utf-8", errors="replace")
        scanned += 1
        if ABSOLUTE_PATH.search(text):
            problems.append(f"{path.relative_to(root)}: contains an absolute local path")
        for match in EMAIL.findall(text):
            if not match.endswith((".png", ".jpg", ".json")):
                problems.append(f"{path.relative_to(root)}: contains an email address")
                break
    return scanned


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    problems: list[str] = []
    summary = {
        "JSON and JSONL files": check_json(root, problems),
        "model response rows": check_predictions(root, problems),
        "audited images": check_audit(root, problems),
        "flight frames": check_flight(root, problems),
        "schemas": check_schemas(root, problems),
        "text files scanned for paths and emails": check_privacy(root, problems),
    }
    for label, count in summary.items():
        print(f"{count:>7,}  {label}")
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for problem in problems[:200]:
            print(f"  {problem}")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
