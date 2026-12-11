# Synthetic data sources

The active patient-profile pipeline uses the v3 synthetic dataset. The files below are present in this repository; see the [data model guide](README.md) for the import and validation commands.

| File | Role |
| --- | --- |
| [`data/raw/patients_synthetiques_v3.csv.gz`](data/raw/patients_synthetiques_v3.csv.gz) | Raw synthetic input to [`profile_importer.py`](src/hla_data_model/profile_importer.py). |
| [`data/processed/patient-profiles/`](data/processed/patient-profiles/README.md) | Normalized kidney-only profiles, scores, separated simulated outcomes, and the import report. |
| [`data/serum_test_history.csv`](data/serum_test_history.csv) | Deterministic synthetic serum history used by the application seed. |
| [`data/scenarios/`](data/scenarios/) | Synthetic source and expected-restitution pairs checked by [`validator.py`](src/hla_data_model/validator.py). |
| [`protocols/ruleset-profile-1.0.0.json`](protocols/ruleset-profile-1.0.0.json) | Versioned profile ruleset for the demonstrator. |

## External research bibliography

These public datasets, clinical publications, and official reports were recorded as references for earlier synthetic-generation research. They are retained for provenance, not as inputs read by the current v3 importer or as evidence that the v3 scenarios were clinically validated. No real patient record is copied into Ariane.

### Public datasets

| Key | Public dataset | Reported license | Historical context |
| --- | --- | --- | --- |
| `bresil_waitlist` | 48,153 kidney-transplant candidates on the São Paulo state waiting list; Kaggle `waitlist-kidney-brazil`, derived from a 2021 PLOS ONE paper | CC BY-NC 4.0 | Reference for associations used in earlier synthetic-generation research; no patient record is copied. |
| `mendeley_uk` | 436 kidney recipients from a UK center, 2014–2019; [Mendeley Data](https://doi.org/10.17632/3vdszzmz2n.1) | CC BY 4.0 | Reference from earlier model-evaluation research; no current v3 import dependency. |
| `eurotransplant` | HLA-A, HLA-B, and HLA-DR antigen frequencies from the R package `histoc` | Source-specific | Reference for synthetic HLA frequency assumptions; no current v3 import dependency. |

### Published literature and official reports

The keys below come from the earlier bibliography. They are reference identifiers, not source tags in the current v3 code.

| Key | Reference |
| --- | --- |
| `heaphy2014` | [PMID 24731101](https://pubmed.ncbi.nlm.nih.gov/24731101/) |
| `kamburova2018` | [PMID 29464832](https://pubmed.ncbi.nlm.nih.gov/29464832/) |
| `abm2025` | [French Biomedicine Agency 2025 kidney-transplant report](https://rams-back.agence-biomedecine.fr/uploads/30921_ABM_PG_Organes_Rein2025_b3123a20d8.pdf) |
| `ali2026` | [PMID 41492942](https://pubmed.ncbi.nlm.nih.gov/41492942/) |
| `amico2009` | [PMID 19502960](https://pubmed.ncbi.nlm.nih.gov/19502960/) |
| `anzdata2026` | [PMID 42627662](https://pubmed.ncbi.nlm.nih.gov/42627662/) |
| `augustine2012` | [PMID 22955228](https://pubmed.ncbi.nlm.nih.gov/22955228/) |
| `azegami2023` | [PMID 36705051](https://pubmed.ncbi.nlm.nih.gov/36705051/) |
| `balzer2020` | [PMID 31705694](https://pubmed.ncbi.nlm.nih.gov/31705694/) |
| `betjes2023` | [PMID 38188697](https://pubmed.ncbi.nlm.nih.gov/38188697/) |
| `betjes2026` | [PMID 42170034](https://pubmed.ncbi.nlm.nih.gov/42170034/) |
| `bunnapradist2006` | [PMID 16969282](https://pubmed.ncbi.nlm.nih.gov/16969282/) |
| `buttigieg2019` | [PMID 30508114](https://pubmed.ncbi.nlm.nih.gov/30508114/) |
| `chen2026` | [PMID 42508609](https://pubmed.ncbi.nlm.nih.gov/42508609/) |
| `cochrane2024` | [PMID 39698949](https://pubmed.ncbi.nlm.nih.gov/39698949/) |
| `dekervel2025` | [PMID 41141529](https://pubmed.ncbi.nlm.nih.gov/41141529/) |
| `divat2012` | [PMID 23110130](https://pubmed.ncbi.nlm.nih.gov/23110130/) |
| `gupta2024` | [PMID 38463548](https://pubmed.ncbi.nlm.nih.gov/38463548/) |
| `hill2023` | [PMID 36748802](https://pubmed.ncbi.nlm.nih.gov/36748802/) |
| `johal2017` | [PMID 28510327](https://pubmed.ncbi.nlm.nih.gov/28510327/) |
| `katalinic2017` | [PMID 29225816](https://pubmed.ncbi.nlm.nih.gov/29225816/) |
| `kotry2024` | [PMID 39055708](https://pubmed.ncbi.nlm.nih.gov/39055708/) |
| `lan2021` | [PMID 33495290](https://pubmed.ncbi.nlm.nih.gov/33495290/) |
| `leeaphorn2018` | [PMID 29685925](https://pubmed.ncbi.nlm.nih.gov/29685925/) |
| `lefaucheur2010` | [PMID 20634297](https://pubmed.ncbi.nlm.nih.gov/20634297/) |
| `leffell2014` | [PMID 24300013](https://pubmed.ncbi.nlm.nih.gov/24300013/) |
| `lopes2015` | [PMID 26036480](https://pubmed.ncbi.nlm.nih.gov/26036480/) |
| `lucisano2020` | [PMID 31529621](https://pubmed.ncbi.nlm.nih.gov/31529621/) |
| `mohan2012` | [PMID 23160511](https://pubmed.ncbi.nlm.nih.gov/23160511/) |
| `pernin2017` is a conference abstract, not an indexed full paper.

The [raw-data notes](data/raw/README.md) and [processed-data notes](data/processed/patient-profiles/README.md) describe the active artifacts and their limits. The import report records input hashes, exclusions, contradictions, and distributions. These synthetic files and simulated outcomes are not evidence of clinical performance.
