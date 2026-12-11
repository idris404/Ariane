from app.analysis.schemas import AnalysisResultRead
from app.constants.analysis import DEMO_ANALYSIS_RESULT


class AnalysisService:
    """Provides the analysis result.

    This currently returns the synthetic demonstration case. Any future model
    connection belongs here, leaving the router unchanged.
    """

    def get_result(self) -> AnalysisResultRead:
        return AnalysisResultRead.model_validate(DEMO_ANALYSIS_RESULT)
