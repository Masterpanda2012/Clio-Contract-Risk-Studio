from __future__ import annotations

from app.models import ClauseType, NegotiationHint, RiskTier


def negotiation_hint(
    clause_type: ClauseType,
    risk_tier: RiskTier,
    signals: list[str],
) -> NegotiationHint | None:
    if risk_tier == RiskTier.low:
        return None

    signal_blob = " ".join(signals).lower()

    if "unlimited" in signal_blob or clause_type == ClauseType.liability:
        return NegotiationHint(
            label="Cap liability",
            suggested_language=(
                "Each party's aggregate liability under this Agreement shall not exceed "
                "the fees paid in the twelve (12) months preceding the claim, except for "
                "fraud, willful misconduct, or breach of confidentiality."
            ),
            rationale="Market practice is a mutual cap with carve-outs for serious misconduct.",
        )

    if clause_type == ClauseType.indemnification or "indemn" in signal_blob:
        return NegotiationHint(
            label="Mutual indemnity scope",
            suggested_language=(
                "Each party will indemnify the other only for third-party claims arising from "
                "that party's negligence or breach of this Agreement, subject to the liability cap."
            ),
            rationale="Narrows one-sided or open-ended indemnity to fault-based third-party claims.",
        )

    if clause_type == ClauseType.ip or "ip" in signal_blob:
        return NegotiationHint(
            label="License-back for pre-existing IP",
            suggested_language=(
                "Each party retains ownership of its pre-existing materials. "
                "Deliverables are licensed to Client upon full payment; "
                "Provider receives a non-exclusive license to internal tools and know-how."
            ),
            rationale="Avoids broad assignment of background IP and tools.",
        )

    if "auto-renew" in signal_blob or clause_type == ClauseType.termination:
        return NegotiationHint(
            label="Opt-out renewal",
            suggested_language=(
                "The term renews for successive one-year periods unless either party gives "
                "written notice of non-renewal at least sixty (60) days before the end of the then-current term."
            ),
            rationale="Symmetric notice window reduces surprise auto-renewal disputes.",
        )

    if clause_type == ClauseType.dispute:
        return NegotiationHint(
            label="Neutral forum",
            suggested_language=(
                "Disputes will be resolved in the courts of [mutually agreed region] "
                "or, at either party's election, binding arbitration under [rules] in [city]."
            ),
            rationale="Balances forum selection with an arbitration option.",
        )

    return NegotiationHint(
        label="Clarify ambiguous duty",
        suggested_language=(
            "Obligations described as 'reasonable' or 'as needed' will be performed "
            "in a commercially reasonable manner consistent with industry practice."
        ),
        rationale="Replaces vague standards with an objective reasonableness hook.",
    )
