"""Seed patients, synthetic records, serum tests, events, and the demo account.

    uv run python -m app.seed [--csv PATH] [--serum-csv PATH]
        [--only patients|synthetic|serum|history|featured|users] [--all-patients] [--reset]
        (run from web/backend/)

By default, `patients` loads the 999 records with serum history. `featured` adds
one synthetic patient, for 1,000 total. `--all-patients` loads all 51,000 CSV rows.

Synthetic records, serum tests, and event history depend on existing patients
linked by `patient_id`. Those stages are replayable and use one transaction.

`featured` adds a separate synthetic record defined in
`constants/featured_patient.py`; its `patient_id` sorts first in the queues.

`users` creates the local demo account from `SEED_USER_EMAIL` and
`SEED_USER_PASSWORD` in web/.env. It runs last in its own session. Invalid
credentials or CSV data stop the seed before account creation. `--reset` leaves
the `user` table intact.

There is no migration tool. If a table schema has changed, the seed refuses to
continue; `--reset` recreates the four data tables with stable IDs.
"""

import argparse
import asyncio
import sys
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path

from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy import Connection, Table, inspect

from app.constants.seed import (
    DEFAULT_PATIENTS_CSV_PATH,
    DEFAULT_SERUM_HISTORY_CSV_PATH,
    SeedStage,
)
from app.core.database import Base, async_session_maker, engine
from app.core.exceptions import SeedError
from app.core.security import build_password_helper
from app.featured_patient.seed import FeaturedSeedReport, seed_featured_patient
from app.patient_history.entity import PatientHistory
from app.patient_history.repository import PatientHistoryRepository
from app.patient_history.seed import HistorySeedReport, seed_patient_history
from app.patients.entity import Patient
from app.patients.repository import PatientRepository
from app.patients.seed import PatientSeedReport, seed_patients
from app.patients.services import PatientService
from app.serum_tests.entity import SerumTest
from app.serum_tests.repository import SerumTestRepository
from app.serum_tests.seed import SerumSeedReport, read_serum_patient_ids, seed_serum_tests
from app.signatures.entity import PatientSignature
from app.synthetic_patients.entity import SyntheticPatient
from app.synthetic_patients.repository import SyntheticPatientRepository
from app.synthetic_patients.seed import SyntheticSeedReport, seed_synthetic_patients
from app.users.entity import User
from app.users.seed import DemoUser, UserSeedReport, load_demo_user, seed_users
from app.users.services import UserManager

# Creation order (patients first: foreign keys point to them).
TABLES: Sequence[Table] = (
    Patient.__table__,
    SyntheticPatient.__table__,
    SerumTest.__table__,
    PatientHistory.__table__,
)

# Created if absent but never deleted by `--reset`: human accounts and signatures.
PERSISTENT_TABLES: Sequence[Table] = (User.__table__, PatientSignature.__table__)


@dataclass(frozen=True)
class SeedReport:
    patients: PatientSeedReport | None  # None: step not executed
    synthetic_patients: SyntheticSeedReport | None
    serum_tests: SerumSeedReport | None = None
    patient_history: HistorySeedReport | None = None
    users: UserSeedReport | None = None
    featured_patient: FeaturedSeedReport | None = None


async def run_seed(
    csv_path: Path,
    patient_repository: PatientRepository,
    synthetic_repository: SyntheticPatientRepository,
    serum_repository: SerumTestRepository,
    history_repository: PatientHistoryRepository,
    only: SeedStage | None = None,
    serum_csv_path: Path | None = None,
    user_manager: UserManager | None = None,
    demo_user: DemoUser | None = None,
    patient_ids: Collection[str] | None = None,
) -> SeedReport:
    patients_report = synthetic_report = serum_report = history_report = users_report = None
    featured_report = None
    patients = PatientService(patient_repository)
    if only in (None, SeedStage.PATIENTS):
        patients_report = await seed_patients(patient_repository, csv_path, patient_ids)
    if only in (None, SeedStage.SYNTHETIC_PATIENTS):
        synthetic_report = await seed_synthetic_patients(synthetic_repository, patients, csv_path)
    if only in (None, SeedStage.SERUM_TESTS):
        if serum_csv_path is None:
            raise SeedError("chemin du CSV d'historique sérique manquant")
        serum_report = await seed_serum_tests(serum_repository, patients, serum_csv_path)
    if only in (None, SeedStage.PATIENT_HISTORY):
        history_report = await seed_patient_history(history_repository, patients)
    if only in (None, SeedStage.FEATURED_PATIENT):
        featured_report = await seed_featured_patient(
            patient_repository, serum_repository, history_repository
        )
    if only in (None, SeedStage.USERS):
        if user_manager is None or demo_user is None:
            raise SeedError("gestionnaire d'utilisateurs ou compte de démonstration manquant")
        users_report = await seed_users(user_manager, demo_user)
    return SeedReport(
        patients_report,
        synthetic_report,
        serum_report,
        history_report,
        users_report,
        featured_report,
    )


def find_outdated_tables(connection: Connection) -> list[str]:
    """Existing tables whose columns are no longer those of the entity."""
    inspector = inspect(connection)
    outdated = []
    for table in TABLES:
        if inspector.has_table(table.name):
            existing = {column["name"] for column in inspector.get_columns(table.name)}
            if existing != {column.name for column in table.columns}:
                outdated.append(table.name)
    return outdated


async def prepare_tables(reset: bool) -> None:
    """Creates the missing tables (like `lifespan`), or recreates them if `reset`."""
    async with engine.begin() as connection:
        if reset:
            await connection.run_sync(Base.metadata.drop_all, tables=TABLES)
        outdated = await connection.run_sync(find_outdated_tables)
        if outdated:
            raise SeedError(
                f"schéma obsolète pour {', '.join(outdated)} : relancer avec --reset "
                "(recrée les tables patients, patients_synthetiques, serum_tests et "
                "patient_history ; leurs données se régénèrent depuis les CSV et les "
                "événements fictifs)"
            )
        await connection.run_sync(Base.metadata.create_all, tables=(*TABLES, *PERSISTENT_TABLES))


async def main(
    csv_path: Path,
    serum_csv_path: Path,
    only: SeedStage | None = None,
    reset: bool = False,
    all_patients: bool = False,
) -> SeedReport:
    try:
        # Before any work: an incomplete .env should not cost reading 51,000 lines.
        demo_user = load_demo_user() if only in (None, SeedStage.USERS) else None
        # The patient set: those who have a serum history, except `--all-patients`.
        patient_ids = (
            None
            if all_patients or only not in (None, SeedStage.PATIENTS)
            else read_serum_patient_ids(serum_csv_path)
        )
        await prepare_tables(reset)
        # Separate session for users: the FastAPI Users adapter makes its own `commit`.
        async with async_session_maker() as user_session:
            user_manager = UserManager(
                SQLAlchemyUserDatabase(user_session, User), build_password_helper()
            )
            # A single transaction: all or nothing, an invalid CSV en route inserts nothing.
            async with async_session_maker() as session, session.begin():
                return await run_seed(
                    csv_path,
                    PatientRepository(session),
                    SyntheticPatientRepository(session),
                    SerumTestRepository(session),
                    PatientHistoryRepository(session),
                    only,
                    serum_csv_path,
                    user_manager,
                    demo_user,
                    patient_ids,
                )
    finally:
        await engine.dispose()


def describe(report: SeedReport) -> list[str]:
    lines = []
    if report.patients:
        read, inserted = report.patients.read, report.patients.inserted
        skipped = f", {report.patients.skipped} hors du jeu (ignorés)" if report.patients.skipped else ""
        lines.append(
            f"patients : {read} lignes lues, {inserted} insérés, {read - inserted} déjà présents"
            f"{skipped}"
        )
    if report.synthetic_patients:
        synthetic = report.synthetic_patients
        already = synthetic.read - synthetic.without_patient - synthetic.inserted
        lines.append(
            f"patients synthétiques : {synthetic.read} lignes lues, {synthetic.inserted} insérés, "
            f"{already} déjà présents, {synthetic.without_patient} sans patient (ignorés)"
        )
    if report.serum_tests:
        serum = report.serum_tests
        already = serum.read - serum.without_patient - serum.inserted
        lines.append(
            f"tests sériques : {serum.read} lignes lues, {serum.inserted} insérés, "
            f"{already} déjà présents, {serum.without_patient} sans patient (ignorés)"
        )
    if report.patient_history:
        history = report.patient_history
        already = history.read - history.without_patient - history.inserted
        lines.append(
            f"historique : {history.read} événements, {history.inserted} insérés, "
            f"{already} déjà présents, {history.without_patient} sans patient (ignorés)"
        )
    if report.featured_patient:
        featured = report.featured_patient
        lines.append(
            f"patient mis en avant : {featured.patients} patient, {featured.serum_tests} tests "
            f"sériques, {featured.history} événements insérés (0 : déjà présent)"
        )
    if report.users:
        lines.append(
            "compte de démonstration : "
            + ("créé" if report.users.created else "déjà présent, inchangé")
        )
    return lines


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Ingère les CSV patients, synthétiques et sériques, l'historique fictif, "
            "le patient mis en avant, puis le compte de démonstration."
        )
    )
    parser.add_argument("--csv", type=Path, default=DEFAULT_PATIENTS_CSV_PATH)
    parser.add_argument("--serum-csv", type=Path, default=DEFAULT_SERUM_HISTORY_CSV_PATH)
    parser.add_argument("--only", type=SeedStage, choices=list(SeedStage), default=None)
    parser.add_argument(
        "--all-patients",
        action="store_true",
        help=(
            "charge tout le CSV des patients (51 000 lignes) au lieu des seuls patients qui "
            "ont un historique sérique"
        ),
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help=(
            "supprime et recrée patients, patients_synthetiques, serum_tests et "
            "patient_history avant le seed"
        ),
    )
    args = parser.parse_args()
    if args.reset and args.only:
        parser.error("--reset recrée les quatre tables : incompatible avec --only")
    return args


if __name__ == "__main__":
    args = parse_args()
    try:
        report = asyncio.run(main(args.csv, args.serum_csv, args.only, args.reset, args.all_patients))
    except SeedError as error:
        sys.exit(f"erreur : {error}")
    if args.reset:
        print("tables patients, patients_synthetiques, serum_tests et patient_history recréées")
    print("\n".join(describe(report)))
