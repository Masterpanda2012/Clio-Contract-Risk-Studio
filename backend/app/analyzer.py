from __future__ import annotations

from app.models import (
    AnalyzeRequest,
    AnalyzeResponse,
    ClauseCard,
    ClauseType,
    RiskTier,
    SourceSpan,
)
from app.negotiation import negotiation_hint
from app.parser import classify_heading, split_clauses
from app.plain import to_plain_english
from app.risk import score_clause

DISCLAIMER = (
    "First-pass contract assistant only — not legal advice. "
    "All outputs require review by a licensed attorney before reliance."
)


def analyze_contract(body: AnalyzeRequest) -> AnalyzeResponse:
    title = body.title or "Contract review"
    clauses_raw = split_clauses(body.text)

    cards: list[ClauseCard] = []
    for i, raw in enumerate(clauses_raw):
        ctype_str = classify_heading(raw.heading, raw.body)
        try:
            ctype = ClauseType(ctype_str)
        except ValueError:
            ctype = ClauseType.general

        tier, score, signals = score_clause(raw.body, ctype_str)
        plain = to_plain_english(raw.heading, raw.body, ctype_str)
        excerpt = raw.body[:160] + ("..." if len(raw.body) > 160 else "")
        hint = negotiation_hint(ctype, tier, signals)

        cards.append(
            ClauseCard(
                id=f"c{i + 1}",
                heading=raw.heading,
                clause_type=ctype,
                original_text=raw.body,
                plain_english=plain,
                risk_tier=tier,
                risk_score=score,
                risk_signals=signals,
                anchor=SourceSpan(
                    start_offset=raw.start_offset,
                    end_offset=raw.end_offset,
                    excerpt=excerpt,
                ),
                negotiation=hint,
            )
        )

    high = sum(1 for c in cards if c.risk_tier == RiskTier.high)
    med = sum(1 for c in cards if c.risk_tier == RiskTier.medium)
    low = sum(1 for c in cards if c.risk_tier == RiskTier.low)

    if high >= 2 or (high >= 1 and med >= 2):
        overall = RiskTier.high
    elif high >= 1 or med >= 2:
        overall = RiskTier.medium
    else:
        overall = RiskTier.low

    heat_map = [
        {
            "id": c.id,
            "heading": c.heading[:48],
            "risk_tier": c.risk_tier.value,
            "risk_score": c.risk_score,
        }
        for c in cards
    ]

    return AnalyzeResponse(
        title=title,
        clause_count=len(cards),
        high_risk_count=high,
        medium_risk_count=med,
        low_risk_count=low,
        overall_risk=overall,
        clauses=cards,
        heat_map=heat_map,
        disclaimer=DISCLAIMER,
    )
