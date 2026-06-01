from __future__ import annotations

import json
import re
from pathlib import Path

from app.models import ClauseType, RiskTier

_TAXONOMY_PATH = Path(__file__).resolve().parent.parent / "data" / "risk_taxonomy.json"


def _load_taxonomy() -> dict:
    with _TAXONOMY_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def score_clause(body: str, clause_type: str) -> tuple[RiskTier, int, list[str]]:
    text = body.lower()
    signals: list[str] = []
    score = 12

    tax = _load_taxonomy()
    for row in tax["high_signals"]:
        if row["pattern"].lower() in text:
            signals.append(row["label"])
            score += 28

    for row in tax["medium_signals"]:
        if row["pattern"].lower() in text:
            signals.append(row["label"])
            score += 12

    if clause_type in ("liability", "indemnification", "ip"):
        score += 8
    if re.search(r"\b(unlimited|without limit|in no event less)\b", text):
        if "Unlimited liability exposure" not in signals:
            signals.append("Unlimited or uncapped exposure language")
        score += 15

    if len(body) > 1200 and clause_type == "general":
        signals.append("Dense clause — manual review recommended")
        score += 5

    score = min(100, score)
    if score >= 65 or len([s for s in signals if "Unlimited" in s or "IP" in s or "indemn" in s.lower()]):
        tier = RiskTier.high
    elif score >= 35:
        tier = RiskTier.medium
    else:
        tier = RiskTier.low

    if not signals and tier == RiskTier.low:
        signals.append("No high-priority flags in rules pass")

    return tier, score, signals[:6]
