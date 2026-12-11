from typing import Final

ANALYSIS_ROUTER_PREFIX: Final = "/analysis"
ANALYSIS_ROUTER_TAG: Final = "analysis"
ANALYSIS_RESULT_PATH: Final = "/result"

# Synthetic case served by the public endpoint; no real patient record is copied.
# Statuses, categories, and reasons come from the sample; empty arrays do not define item shapes.
DEMO_ANALYSIS_RESULT: Final = {
    "case_id": "SYN-CASE-001",
    "synthetic": True,
    "phase": "pre_transplant",
    "profile": {
        "profile_score": 4,
        "score_status": "pending_review",
        "proposed_risk_category": "medium",
        "category_status": "pending_review",
        "factors": [],
        "missing_data": [],
    },
    "assays": [],
    "history_pattern": "negative_constant",
    "history_pattern_status": "pending_review",
    "trend": "stable",
    "discordances": [],
    "review_status": "human_review_required",
    "candidate_for_simplified_review": False,
    "triggered_rules": [],
    "ruleset_version": "pending_review",
    "uncertainties": [],
    "human_validation_required": True,
    "provenance": {
        "source_record_copied": False,
        "generator_version": "demo-v1",
    },
}
