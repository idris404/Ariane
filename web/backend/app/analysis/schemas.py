from typing import Any, Literal

from pydantic import BaseModel


class RiskProfileRead(BaseModel):
    profile_score: int
    score_status: str
    proposed_risk_category: str
    category_status: str
    # Any: the sample provided has these empty lists, the shape of their elements remains to be specified.
    factors: list[Any]
    missing_data: list[Any]


class ProvenanceRead(BaseModel):
    source_record_copied: bool
    generator_version: str


class AnalysisResultRead(BaseModel):
    """Output: analysis result of a case.

    `synthetic` is always `True` on this public route. Real patient data would
    require an authenticated route and a separate schema.
    """

    case_id: str
    synthetic: Literal[True]
    phase: str
    profile: RiskProfileRead
    # Any: empty lists in the sample provided, form of elements to be specified.
    assays: list[Any]
    history_pattern: str
    history_pattern_status: str
    trend: str
    discordances: list[Any]
    review_status: str
    candidate_for_simplified_review: bool
    triggered_rules: list[Any]
    ruleset_version: str
    uncertainties: list[Any]
    human_validation_required: bool
    provenance: ProvenanceRead
