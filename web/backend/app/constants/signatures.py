from typing import Final

from app.constants.serum_tests import SerumProfile

# Routes
SIGNATURES_ROUTER_PREFIX: Final = "/signatures"
SIGNATURES_ROUTER_TAG: Final = "signatures"
SIGN_QUEUE_PATH: Final = "/queue"
PATIENT_ALREADY_SIGNED_CODE: Final = "PATIENT_ALREADY_SIGNED"

# Table `patient_signatures`: clinical validation per patient.
PATIENT_SIGNATURES_TABLE_NAME: Final = "patient_signatures"

#“To sign” queue: constant synthetic cases proposed for human validation.
SIGN_QUEUE_SIZE: Final = 5
SIGN_QUEUE_PROFILE: Final = SerumProfile.CONSTANT
