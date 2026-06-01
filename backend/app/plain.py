from __future__ import annotations

import re


def to_plain_english(heading: str, body: str, clause_type: str) -> str:
    """Rules-first plain-English summary — not a substitute for lawyer review."""
    text = re.sub(r"\s+", " ", body).strip()
    if len(text) < 40:
        return text

    sentences = re.split(r"(?<=[.;])\s+", text)
    lead = sentences[0][:280] if sentences else text[:280]

    type_intros = {
        "liability": "This section limits (or does not limit) how much each party can be sued for.",
        "indemnification": "This section says who pays legal costs if something goes wrong.",
        "ip": "This section defines who owns work product and related intellectual property.",
        "termination": "This section explains how either party can end the agreement.",
        "confidentiality": "This section restricts how shared information can be used or disclosed.",
        "payment": "This section sets fees, invoicing, and payment timing.",
        "dispute": "This section picks courts or arbitration if there is a dispute.",
        "term": "This section sets how long the agreement runs.",
        "parties": "This section identifies who is entering the agreement.",
    }
    intro = type_intros.get(clause_type, "This section sets obligations between the parties.")

    if "shall" in text.lower() or "must" in text.lower():
        intro += " It includes mandatory duties."

    plain = f"{intro} In plain terms: {lead}"
    if len(plain) > 520:
        plain = plain[:517] + "..."
    return plain
