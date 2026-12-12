#!/usr/bin/env python3
"""Write one honest wallet line to the entry file.

The line is the wallet speaking the day after payday, naming the exact
drains that emptied it: the landlord, a brother's loan, and a grocery run.
"""

import os
import sys
from pathlib import Path

LINE = (
    "Yesterday I couldn't close. Today I echo — ask the $925 landlord, "
    "your brother's $200 'till Friday,' and the $86 'just milk' shop "
    "where the salary went."
)

MAX_CHARS = 200


def validate(line: str) -> str:
    """Fail loudly if a future edit breaks the gate's caps."""
    assert isinstance(line, str), "entry must be text"
    assert "\n" not in line and "\r" not in line, "entry must be one line"
    assert 1 <= len(line) <= MAX_CHARS, (
        f"entry must be 1-{MAX_CHARS} characters, got {len(line)}"
    )
    assert line.strip(), "entry must not be only whitespace"
    # Raises UnicodeEncodeError if the text cannot be written as UTF-8.
    line.encode("utf-8", errors="strict")
    return line


def verify_round_trip(output: Path, expected: str) -> None:
    """Read the written file back and fail if it is not exactly the line."""
    try:
        raw = output.read_bytes()
    except OSError as exc:
        print(f"error: cannot read back {output}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    try:
        # Strict decode proves the bytes on disk are valid UTF-8.
        written = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        print(f"error: {output} is not valid UTF-8: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    try:
        # Re-validate what is actually on disk: one line, 1-200 chars,
        # not whitespace only.
        validate(written)
    except AssertionError as exc:
        print(f"error: written entry failed validation: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    if written != expected:
        print(
            "error: written entry does not match the intended line\n"
            f"  expected: {expected!r}\n"
            f"  written:  {written!r}",
            file=sys.stderr,
        )
        raise SystemExit(1)


def main() -> None:
    line = validate(LINE)
    output = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(line, encoding="utf-8")
    verify_round_trip(output, line)
    print(line)


if __name__ == "__main__":
    main()
