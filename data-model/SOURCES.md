# Synthetic data sources

The active patient-profile pipeline uses the v3 synthetic dataset. The files below are present in this repository; see the [data model guide](README.md) for the import and validation commands.

| File | Role |
| --- | --- |
| [`data/raw/patients_synthetiques_v3.csv.gz`](data/raw/patients_synthetiques_v3.csv.gz) | Raw synthetic input to [`profile_importer.py`](src/hla_data_model/profile_importer.py). |
| [`data/processed/patient-profiles/`](data/processed/patient-profiles/README.md) | Normalized kidney-only profiles, scores, separated simulated outcomes, and the import report. |
| [`data/serum_test_history.csv`](data/serum_test_history.csv) | Deterministic synthetic serum history used by the application seed. |
| [`data/scenarios/`](data/scenarios/) | Synthetic source and expected-restitution pairs checked by [`validator.py`](src/hla_data_model/validator.py). |
| [`protocols/ruleset-profile-1.0.0.json`](protocols/ruleset-profile-1.0.0.json) | Versioned profile ruleset for the demonstrator. |

The [raw-data notes](data/raw/README.md) and [processed-data notes](data/processed/patient-profiles/README.md) describe the active artifacts and their limits. The import report records input hashes, exclusions, contradictions, and distributions. These synthetic files and simulated outcomes are not evidence of clinical performance.
