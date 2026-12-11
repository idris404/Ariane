import uuid
from datetime import date, datetime
from typing import Annotated

from sqlalchemy import DateTime, ForeignKey, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.patients import PATIENT_CODE_MAX_LENGTH, PATIENTS_TABLE_NAME
from app.constants.synthetic_patients import CATEGORY_MAX_LENGTH, SYNTHETIC_PATIENTS_TABLE_NAME
from app.core.database import Base
from app.patients.entity import GenderColumn, Patient

# Categorical column (status, type, description) and free text (lists of dates, HLA, etc.).
Category = Annotated[str, mapped_column(String(CATEGORY_MAX_LENGTH))]
FreeText = Annotated[str, mapped_column(Text)]


class SyntheticPatient(Base):
    """Table `patients_synthetiques`: a row from the CSV `patients_synthetiques_v3.csv`.

    Same columns as the CSV, in the same order, plus `id` (technical primary key) and
    `created_at`. `patient_id` is the `patient_id` column of the CSV and the foreign key to
    `patients.patient_id` (not to `patients.id`): a patient can have several synthetic patients, so `patient_id` is not unique here. Columns prefixed with `_` are the
    ground truths of the generator (results to be found), not input data.
    Non-nullable = column always populated in the CSV; nullable = sometimes empty."""

    __tablename__ = SYNTHETIC_PATIENTS_TABLE_NAME

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # --- Identification ---
    # Deleting a patient deletes its synthetic patients (database side).
    patient_id: Mapped[str] = mapped_column(
        String(PATIENT_CODE_MAX_LENGTH),
        ForeignKey(f"{PATIENTS_TABLE_NAME}.patient_id", ondelete="CASCADE"),
        index=True,
    )
    # `lazy="raise"`: In async code, implicit access would fail in an obscure way. We load
    # explicitly (`selectinload`) or we do not touch the relationship.
    patient: Mapped[Patient] = relationship(lazy="raise")
    jeu: Mapped[Category]
    synthetic: Mapped[bool]
    date_reference: Mapped[date]
    date_naissance: Mapped[date | None]
    age: Mapped[int | None]
    sexe: Mapped[GenderColumn]

    #--- HLA of recipient ---
    hla_a: Mapped[Category]
    hla_b: Mapped[Category]
    hla_dr: Mapped[Category]
    hla_dq: Mapped[Category]

    # --- Parcours de greffe ---
    phase: Mapped[Category]
    statut_parcours: Mapped[Category]
    statut_date: Mapped[date]
    organe: Mapped[Category]
    maladie_renale_initiale: Mapped[Category]
    date_greffe_actuelle: Mapped[date | None]
    type_donneur: Mapped[Category | None]
    donneur_actuel_hla: Mapped[FreeText | None]

    # --- Grossesses ---
    grossesse_statut: Mapped[Category]
    grossesse_nombre: Mapped[int | None]
    grossesse_annees: Mapped[FreeText | None]

    # --- Transfusions ---
    transfusion_statut: Mapped[Category]
    transfusion_nombre: Mapped[int | None]
    transfusion_frequence: Mapped[Category | None]
    transfusion_produits: Mapped[Category | None]
    transfusion_dates: Mapped[FreeText | None]

    #--- Previous transplants ---
    greffe_anterieure_statut: Mapped[Category]
    greffe_anterieure_nombre: Mapped[int | None]
    greffes_anterieures: Mapped[FreeText | None]
    antecedent_rejet: Mapped[Category]

    #--- Background ---
    diabete_statut: Mapped[Category]
    diabete_type: Mapped[Category | None]
    diabete_date: Mapped[date | None]
    hta_statut: Mapped[Category]
    hta_date: Mapped[date | None]
    auto_immune_statut: Mapped[Category]
    auto_immune_type: Mapped[Category | None]
    auto_immune_date: Mapped[date | None]
    auto_immune_etat: Mapped[Category | None]

    # --- Traitements ---
    car_t_statut: Mapped[Category]
    car_t_traitement: Mapped[Category | None]
    car_t_date: Mapped[date | None]
    ac_therapeutique_statut: Mapped[Category]
    ac_therapeutique_molecule: Mapped[Category | None]
    ac_therapeutique_indication: Mapped[Category | None]
    ac_therapeutique_dates: Mapped[FreeText | None]

    # --- Dialyse et suspicion de rejet ---
    dialyse_type: Mapped[Category]
    dialyse_date_debut: Mapped[date | None]
    suspicion_rejet_statut: Mapped[Category]
    suspicion_rejet_date: Mapped[date | None]
    suspicion_rejet_motif: Mapped[Category | None]

    #--- Generator ground truths (CSV columns `_…`) ---
    _issue_statut: Mapped[Category]
    _rejet_1an: Mapped[bool | None]
    _type_rejet: Mapped[Category | None]
    _date_rejet: Mapped[date | None]
    _anomalies_injectees: Mapped[Category | None]
    _verite_groupe: Mapped[Category]
    _verite_tgi: Mapped[float]
    _verite_interdits: Mapped[FreeText | None]
    _verite_dsa: Mapped[FreeText | None]
    _verite_mfi_dsa_max: Mapped[int]
    _verite_p_rejet: Mapped[float | None]
    _verite_p_rejet_donneur_quelconque: Mapped[float]
    _verite_risque_reference: Mapped[float]
