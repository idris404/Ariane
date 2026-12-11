from typing import Final

from app.constants.serum_tests import SerumProfile

# Routes
CONSULTATIONS_ROUTER_PREFIX: Final = "/consultations"
CONSULTATIONS_ROUTER_TAG: Final = "consultations"
CONSULT_QUEUE_PATH: Final = "/queue"

#“To consult” queue: cases where serum monitoring is very fluctuating, to be examined (not to be signed).
CONSULT_QUEUE_PROFILE: Final = SerumProfile.FLUCTUATING
