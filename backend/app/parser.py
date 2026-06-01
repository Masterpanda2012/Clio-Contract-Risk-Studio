from __future__ import annotations

import re
from dataclasses import dataclass

_HEADING = re.compile(
    r"(?m)^(?:\d+(?:\.\d+)*\.?\s+|[A-Z][A-Z0-9\s/&\-]{3,50}\s*$)",
)
_SECTION_BREAK = re.compile(r"\n\s*\n+")


@dataclass
class RawClause:
    heading: str
    body: str
    start_offset: int
    end_offset: int


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").strip()
    text = re.sub(r"[ \t]+\n", "\n", text)
    return text


def split_clauses(text: str) -> list[RawClause]:
    """Split contract into clauses using numbered headings and blank-line blocks."""
    text = normalize_text(text)
    if not text:
        return []

    lines = text.split("\n")
    blocks: list[tuple[str, str, int, int]] = []
    current_heading = "Preamble"
    current_lines: list[str] = []
    block_start = 0
    char_pos = 0

    def flush(end_pos: int) -> None:
        nonlocal current_lines, block_start
        body = "\n".join(current_lines).strip()
        if body or current_heading != "Preamble":
            blocks.append((current_heading, body, block_start, end_pos))
        current_lines = []

    for line in lines:
        line_start = char_pos
        stripped = line.strip()
        is_heading = bool(
            stripped
            and (
                re.match(r"^\d+(\.\d+)*\.?\s+[A-Za-z]", stripped)
                or (stripped.isupper() and 4 <= len(stripped) <= 60)
                or re.match(r"^(ARTICLE|SECTION)\s+\d+", stripped, re.I)
            )
        )
        if is_heading and current_lines:
            flush(line_start)
            current_heading = stripped[:80]
            block_start = line_start
            current_lines = []
            char_pos += len(line) + 1
            continue
        if is_heading and not current_lines:
            current_heading = stripped[:80]
            block_start = line_start
        else:
            current_lines.append(line)
        char_pos += len(line) + 1

    flush(len(text))

    if len(blocks) <= 1 and len(text) > 400:
        parts = _SECTION_BREAK.split(text)
        blocks = []
        offset = 0
        for i, part in enumerate(parts):
            part = part.strip()
            if not part:
                continue
            first_line = part.split("\n", 1)[0].strip()
            heading = first_line if len(first_line) < 80 else f"Section {i + 1}"
            start = text.find(part, offset)
            if start < 0:
                start = offset
            end = start + len(part)
            blocks.append((heading, part, start, end))
            offset = end

    return [
        RawClause(heading=h, body=b, start_offset=s, end_offset=e)
        for h, b, s, e in blocks
        if b or h != "Preamble"
    ]


def classify_heading(heading: str, body: str) -> str:
    blob = f"{heading}\n{body}".lower()
    rules = [
        ("liability", ("liability", "limitation of liability", "damages")),
        ("indemnification", ("indemnif", "hold harmless", "defend")),
        ("ip", ("intellectual property", " ip ", "work product", "license grant")),
        ("termination", ("terminat", "cancel", "expire")),
        ("confidentiality", ("confidential", "non-disclosure", "nda")),
        ("payment", ("payment", "fee", "invoice", "compensation")),
        ("dispute", ("governing law", "jurisdiction", "arbitration", "dispute")),
        ("term", ("term", "duration", "effective date")),
        ("parties", ("party", "between", "whereas")),
    ]
    for ctype, keys in rules:
        if any(k in blob for k in keys):
            return ctype
    return "general"
