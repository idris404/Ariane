#!/usr/bin/env python3
"""Generate synthetic longitudinal serum test history.

These values support technical demonstrations, not clinical measurements.
The generator reads the first 1,000 rows with ``date_greffe_actuelle`` from
``data/patients_synthetiques_v3.csv`` and retains each stable ``patient_id``.
It copies the transplant date to ``graft_date`` and simulates all five antigens.

One test is generated for each calendar year from transplant through ``END_DATE``.
The first date cannot precede transplant, and the last cannot exceed ``END_DATE``.
Patients transplanted after ``END_DATE`` receive no tests.
"""

from __future__ import annotations

import math
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Generation settings. Change these constants, not the rest of the script.
# ---------------------------------------------------------------------------

PATIENT_LIMIT = 1000
END_DATE = "2026-11-14"
RANDOM_SEED = 42
POSITIVITY_THRESHOLD = 500

# Profile shares must total 100. Demo defaults have no clinical meaning.
PROFILE_DISTRIBUTION = {
    "A": 71.4,  # 714 constant cases in the serum demo cohort
    "B": 18.6,  # partial fluctuation: 1 or 2 antigens vary
    "C": 10.0,  # high fluctuation: 3 antigens vary, 2 remain constant
}

# Number of antigens allowed to vary by profile.
FLUCTUATING_ANTIGEN_COUNTS = {
    "A": (0, 0),
    "B": (1, 2),
    "C": (3, 3),
}

ANTIGENS = ("B12", "B13", "DR53", "DR51", "DQ10")

# Synthetic MFI-like scale. Positive status depends only on the threshold.
MFI_MIN = 0
MFI_MAX = 15_000
P_INITIAL_POSITIVE = 0.40

# Yearly step for an antigen in profile B.
RELATIVE_STEP = (0.10, 0.40)
ABSOLUTE_STEP_MIN = 80
ABSOLUTE_STEP_MAX = 1_200

# Profile C: each year is sampled independently across a wide range.
# An unstable antigen moves between zero or negative and high positive values.
C_ZERO_PROBABILITY = 0.15
C_NEGATIVE_PROBABILITY = 0.35
C_HIGH_MAX = 12_000
C_MIN_RANGE = 3_000

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SOURCE_CSV = DATA_DIR / "patients_synthetiques_v3.csv"
OUTPUT_CSV = DATA_DIR / "serum_test_history.csv"

SOURCE_ID_COLUMN = "patient_id"
SOURCE_GRAFT_COLUMN = "date_greffe_actuelle"
GRAFT_DATE_COLUMN = "graft_date"
TEST_DATE_COLUMN = "test_date"
PROFILE_COLUMN = "profile"


def colonne_output(antigene: str) -> str:
    """Binary column: 1 if the antigen reaches the threshold, 0 otherwise."""
    return f"{antigene}_output"


OUTPUT_COLUMNS = (
    "patient_id",
    GRAFT_DATE_COLUMN,
    TEST_DATE_COLUMN,
    *(colonne for antigene in ANTIGENS for colonne in (antigene, colonne_output(antigene))),
    PROFILE_COLUMN,
)

PROFILE_LABELS = {
    "A": "full constancy",
    "B": "partial fluctuations",
    "C": "highly fluctuating",
}


def valider_configuration() -> date:
    """Check the constants before any random draw."""
    if PATIENT_LIMIT < 0:
        raise ValueError("PATIENT_LIMIT doit être positif ou nul.")
    if not 0 <= P_INITIAL_POSITIVE <= 1:
        raise ValueError("P_INITIAL_POSITIVE doit être compris entre 0 et 1.")
    if POSITIVITY_THRESHOLD <= MFI_MIN or POSITIVITY_THRESHOLD > MFI_MAX:
        raise ValueError("POSITIVITY_THRESHOLD doit être dans l'intervalle ]MFI_MIN, MFI_MAX].")
    if ABSOLUTE_STEP_MIN <= 0 or ABSOLUTE_STEP_MAX < ABSOLUTE_STEP_MIN:
        raise ValueError("Les pas absolus doivent être strictement positifs et ordonnés.")
    if not 0 < RELATIVE_STEP[0] <= RELATIVE_STEP[1]:
        raise ValueError("RELATIVE_STEP doit être un intervalle relatif strictement positif.")
    if set(PROFILE_DISTRIBUTION) != {"A", "B", "C"}:
        raise ValueError("PROFILE_DISTRIBUTION doit contenir exactement les profils A, B et C.")
    total = sum(PROFILE_DISTRIBUTION.values())
    if abs(total - 100) > 1e-6:
        raise ValueError(f"La somme des profils doit valoir 100 %, obtenu {total}.")
    if any(part < 0 for part in PROFILE_DISTRIBUTION.values()):
        raise ValueError("Les pourcentages de profils ne peuvent pas être négatifs.")
    for profil, (bas, haut) in FLUCTUATING_ANTIGEN_COUNTS.items():
        if not 0 <= bas <= haut <= len(ANTIGENS):
            raise ValueError(f"Nombre d'antigènes fluctuants invalide pour le profil {profil}.")
    if FLUCTUATING_ANTIGEN_COUNTS["A"] != (0, 0):
        raise ValueError("Le profil A ne doit faire fluctuer aucun antigène.")
    if FLUCTUATING_ANTIGEN_COUNTS["B"][1] >= len(ANTIGENS):
        raise ValueError("Le profil B doit conserver au moins un antigène constant.")
    if FLUCTUATING_ANTIGEN_COUNTS["C"][1] >= len(ANTIGENS):
        raise ValueError("Le profil C doit conserver au moins un antigène constant.")
    if not (0 <= C_ZERO_PROBABILITY and C_ZERO_PROBABILITY + C_NEGATIVE_PROBABILITY <= 1):
        raise ValueError("Les probabilités du profil C doivent tenir dans [0, 1].")
    if POSITIVITY_THRESHOLD >= C_HIGH_MAX or C_HIGH_MAX > MFI_MAX:
        raise ValueError("C_HIGH_MAX doit être au-dessus du seuil et au plus égal à MFI_MAX.")
    if C_MIN_RANGE <= 0 or C_MIN_RANGE > C_HIGH_MAX:
        raise ValueError("C_MIN_RANGE doit être compris entre 1 et C_HIGH_MAX.")
    if OUTPUT_CSV.resolve() == SOURCE_CSV.resolve():
        raise ValueError("Le fichier de sortie ne peut pas être le fichier source.")
    return datetime.strptime(END_DATE, "%Y-%m-%d").date()


def comptes_profils(nombre_patients: int) -> dict[str, int]:
    """Converts percentages to whole numbers (largest remainder method)."""
    bruts = {profil: nombre_patients * part / 100 for profil, part in PROFILE_DISTRIBUTION.items()}
    comptes = {profil: math.floor(valeur) for profil, valeur in bruts.items()}
    reste = nombre_patients - sum(comptes.values())
    ordre = sorted(
        bruts,
        key=lambda profil: (bruts[profil] - comptes[profil], profil),
        reverse=True,
    )
    for profil in ordre[:reste]:
        comptes[profil] += 1
    return comptes


def attribuer_profils(nombre_patients: int, rng: random.Random) -> list[str]:
    comptes = comptes_profils(nombre_patients)
    profils = [profil for profil, effectif in comptes.items() for _ in range(effectif)]
    rng.shuffle(profils)
    return profils


def fenetres_annuelles(greffe: date, fin_suivi: date) -> list[tuple[date, date]]:
    """Return inclusive yearly windows bounded by transplant and the cutoff date."""
    if greffe > fin_suivi:
        return []
    fenetres = []
    for annee in range(greffe.year, fin_suivi.year + 1):
        debut = date(annee, 1, 1)
        fin = date(annee, 12, 31)
        if annee == greffe.year:
            debut = greffe
        if annee == fin_suivi.year:
            fin = min(fin, fin_suivi)
        if debut <= fin:
            fenetres.append((debut, fin))
    return fenetres


def date_aleatoire(debut: date, fin: date, rng: random.Random) -> date:
    return debut + timedelta(days=rng.randrange((fin - debut).days + 1))


def clamper(valeur: int) -> int:
    return max(MFI_MIN, min(MFI_MAX, int(valeur)))


def valeur_initiale(rng: random.Random) -> int:
    """Draw a positive or negative starting value independently of profile."""
    if rng.random() < P_INITIAL_POSITIVE:
        exposant = rng.uniform(math.log(POSITIVITY_THRESHOLD), math.log(MFI_MAX))
        return clamper(max(POSITIVITY_THRESHOLD, int(round(math.exp(exposant)))))

    plafond = POSITIVITY_THRESHOLD - 1
    milieu = MFI_MIN + (plafond - MFI_MIN) // 2
    if rng.random() < 0.5:
        return rng.randint(MFI_MIN, milieu)
    return rng.randint(milieu, plafond)


def amplitude(valeur: int, rng: random.Random) -> int:
    """Draw a visible annual step with a randomized minimum."""
    relatif = int(abs(valeur) * rng.uniform(*RELATIVE_STEP))
    plancher = rng.randint(ABSOLUTE_STEP_MIN, ABSOLUTE_STEP_MIN * 3)
    return min(ABSOLUTE_STEP_MAX, max(plancher, relatif))


def pas_suivant(valeur: int, rng: random.Random) -> int:
    """Move forward or backward by one visible step, remaining within the synthetic scale."""
    signe = rng.choice((-1, 1))
    pas = amplitude(valeur, rng)
    suivant = clamper(valeur + signe * pas)
    if suivant == valeur:
        suivant = clamper(valeur - signe * pas)
    if suivant == valeur:
        suivant = clamper(valeur + ABSOLUTE_STEP_MIN if valeur < MFI_MAX else valeur - ABSOLUTE_STEP_MIN)
    return suivant


def valeur_differente(valeur: int, rng: random.Random) -> int:
    if valeur <= MFI_MIN:
        return clamper(valeur + ABSOLUTE_STEP_MIN)
    if valeur >= MFI_MAX:
        return clamper(valeur - ABSOLUTE_STEP_MIN)
    return clamper(valeur + rng.choice((-1, 1)) * ABSOLUTE_STEP_MIN)


def generer_serie(
    baseline: int,
    nombre_tests: int,
    rng: random.Random,
    *,
    fluctue: bool,
) -> list[int]:
    """Return a stable or slowly drifting annual antigen series.

    A constant antigen repeats its initial value. Profile B changes in small
    steps at least once when there are two or more tests.
    """
    if not fluctue or nombre_tests == 1:
        return [baseline] * nombre_tests

    valeurs = [baseline]
    courant = baseline
    for _ in range(nombre_tests - 1):
        courant = pas_suivant(courant, rng)
        valeurs.append(courant)

    if len(set(valeurs)) == 1:
        valeurs[-1] = valeur_differente(valeurs[-2], rng)
    if fluctue and len(set(valeurs)) == 1:
        raise RuntimeError("Un antigène fluctuant est resté constant.")
    return valeurs


def valeur_tres_fluctuante(rng: random.Random) -> int:
    """An isolated measurement of the C profile: zero, negative, or positive on a broad scale."""
    tirage = rng.random()
    if tirage < C_ZERO_PROBABILITY:
        return 0
    if tirage < C_ZERO_PROBABILITY + C_NEGATIVE_PROBABILITY:
        return rng.randint(1, POSITIVITY_THRESHOLD - 1)
    exposant = rng.uniform(math.log(POSITIVITY_THRESHOLD), math.log(C_HIGH_MAX))
    return min(C_HIGH_MAX, max(POSITIVITY_THRESHOLD, int(round(math.exp(exposant)))))


def serie_assez_variable(valeurs: list[int]) -> bool:
    """The gap is wide and, after three tests, the threshold is crossed in both directions."""
    if len(set(valeurs)) <= 1 or max(valeurs) - min(valeurs) < C_MIN_RANGE:
        return False
    if len(valeurs) < 3:
        return True
    return any(valeur < POSITIVITY_THRESHOLD for valeur in valeurs) and any(
        valeur >= POSITIVITY_THRESHOLD for valeur in valeurs
    )


def serie_tres_fluctuante(nombre_tests: int, rng: random.Random) -> list[int]:
    """Sample each year independently across the full profile C range.

    Unlike profile B, values may jump from zero to several thousand.
    """
    if nombre_tests == 1:
        return [valeur_tres_fluctuante(rng)]

    valeurs = [valeur_tres_fluctuante(rng) for _ in range(nombre_tests)]
    for _ in range(40):
        if serie_assez_variable(valeurs):
            return valeurs
        valeurs = [valeur_tres_fluctuante(rng) for _ in range(nombre_tests)]
    if not serie_assez_variable(valeurs):
        valeurs[0] = 0
        valeurs[-1] = C_HIGH_MAX
    return valeurs


def antigene_fluctuants(profil: str, rng: random.Random) -> set[str]:
    bas, haut = FLUCTUATING_ANTIGEN_COUNTS[profil]
    if haut == 0:
        return set()
    return set(rng.sample(ANTIGENS, rng.randint(bas, haut)))


def charger_patients() -> pd.DataFrame:
    if not SOURCE_CSV.is_file():
        raise FileNotFoundError(f"Fichier source introuvable : {SOURCE_CSV}")
    patients = pd.read_csv(SOURCE_CSV, dtype={SOURCE_ID_COLUMN: "string"}, low_memory=False)
    colonnes_manquantes = {SOURCE_ID_COLUMN, SOURCE_GRAFT_COLUMN} - set(patients.columns)
    if colonnes_manquantes:
        raise ValueError(f"Colonnes absentes du fichier source : {sorted(colonnes_manquantes)}")
    patients[SOURCE_GRAFT_COLUMN] = pd.to_datetime(
        patients[SOURCE_GRAFT_COLUMN],
        format="%Y-%m-%d",
        errors="coerce",
    )
    eligible = patients[patients[SOURCE_GRAFT_COLUMN].notna()]
    selection = eligible.head(PATIENT_LIMIT).copy()
    invalides = selection[SOURCE_ID_COLUMN].isna()
    if invalides.any():
        lignes = selection.index[invalides].tolist()
        raise ValueError(f"Identifiant ou date de greffe manquant aux lignes source {lignes}.")
    if selection[SOURCE_ID_COLUMN].duplicated().any():
        raise ValueError("La sélection contient des patient_id en double.")
    return selection


def generer_historique(patients: pd.DataFrame, fin_suivi: date, rng: random.Random) -> pd.DataFrame:
    """Constructs a line per patient and per year of follow-up.

    The drawing order is fixed: profiles, then patients in the order of the file,
    then dates, fluctuating antigens and series in the order of ``ANTIGENS``."""
    profils = attribuer_profils(len(patients), rng)
    lignes: list[dict[str, object]] = []

    for profil, patient in zip(profils, patients.itertuples(index=False)):
        greffe = getattr(patient, SOURCE_GRAFT_COLUMN).date()
        fenetres = fenetres_annuelles(greffe, fin_suivi)
        if not fenetres:
            continue

        dates = [date_aleatoire(debut, fin, rng) for debut, fin in fenetres]
        fluctuants = antigene_fluctuants(profil, rng)
        series = {}
        for antigene in ANTIGENS:
            if profil == "C" and antigene in fluctuants:
                series[antigene] = serie_tres_fluctuante(len(dates), rng)
            else:
                series[antigene] = generer_serie(
                    valeur_initiale(rng),
                    len(dates),
                    rng,
                    fluctue=antigene in fluctuants,
                )

        for index, jour in enumerate(dates):
            ligne = {
                "patient_id": str(getattr(patient, SOURCE_ID_COLUMN)),
                GRAFT_DATE_COLUMN: greffe.isoformat(),
                TEST_DATE_COLUMN: jour.isoformat(),
                PROFILE_COLUMN: profil,
            }
            for antigene in ANTIGENS:
                valeur = series[antigene][index]
                ligne[antigene] = valeur
                # 1 at or above the threshold, 0 below; independent of profile.
                ligne[colonne_output(antigene)] = int(valeur >= POSITIVITY_THRESHOLD)
            lignes.append(ligne)

    historique = pd.DataFrame(lignes, columns=OUTPUT_COLUMNS)
    if not historique.empty:
        for antigene in ANTIGENS:
            historique[antigene] = historique[antigene].astype(int)
            historique[colonne_output(antigene)] = historique[colonne_output(antigene)].astype(int)
    return historique


def verifier(historique: pd.DataFrame, patients: pd.DataFrame, fin_suivi: date) -> dict[str, int]:
    """Rechecks the CSV produced, without trusting the generation again."""
    erreurs: list[str] = []
    if list(historique.columns) != list(OUTPUT_COLUMNS):
        erreurs.append("Les colonnes de sortie ne respectent pas le format demandé.")

    greffes = pd.to_datetime(historique[GRAFT_DATE_COLUMN], format="%Y-%m-%d")
    tests = pd.to_datetime(historique[TEST_DATE_COLUMN], format="%Y-%m-%d")
    fin = pd.Timestamp(fin_suivi)

    tests_avant_greffe = int((tests < greffes).sum())
    tests_apres_limite = int((tests > fin).sum())
    if tests_avant_greffe:
        erreurs.append(f"{tests_avant_greffe} test(s) précèdent la date de greffe.")
    if tests_apres_limite:
        erreurs.append(f"{tests_apres_limite} test(s) dépassent le {fin_suivi.isoformat()}.")

    annees = tests.dt.year
    doublons = int(historique.assign(annee=annees).duplicated(["patient_id", "annee"]).sum())
    if doublons:
        erreurs.append(f"{doublons} doublon(s) patient-année.")

    hors_echelle = 0
    for antigene in ANTIGENS:
        valeurs = historique[antigene]
        hors_echelle += int(((valeurs < MFI_MIN) | (valeurs > MFI_MAX)).sum())
        if ((valeurs >= POSITIVITY_THRESHOLD).sum() == 0) or ((valeurs < POSITIVITY_THRESHOLD).sum() == 0):
            erreurs.append(f"{antigene} ne contient pas à la fois des résultats positifs et négatifs.")
        attendu = (valeurs >= POSITIVITY_THRESHOLD).astype(int)
        sortie = historique[colonne_output(antigene)]
        if not sortie.isin([0, 1]).all() or not sortie.to_numpy().tolist() == attendu.to_numpy().tolist():
            erreurs.append(f"{colonne_output(antigene)} ne correspond pas au seuil de {POSITIVITY_THRESHOLD}.")
    if hors_echelle:
        erreurs.append(f"{hors_echelle} valeur(s) hors de l'échelle [{MFI_MIN}, {MFI_MAX}].")

    profils_par_patient = historique.groupby("patient_id", sort=False)[PROFILE_COLUMN].nunique()
    if (profils_par_patient != 1).any():
        erreurs.append("Un patient porte plusieurs profils.")

    attendus = comptes_profils(len(patients))
    observes = (
        historique.drop_duplicates("patient_id")[PROFILE_COLUMN]
        .value_counts()
        .reindex(PROFILE_DISTRIBUTION, fill_value=0)
        .astype(int)
        .to_dict()
    )
    patients_sans_test = 0
    for _, patient in patients.iterrows():
        greffe = patient[SOURCE_GRAFT_COLUMN].date()
        if greffe > fin_suivi:
            patients_sans_test += 1
    patients_traites = int(historique["patient_id"].nunique())
    if patients_traites + patients_sans_test != len(patients):
        erreurs.append("Le nombre de patients traités ne correspond pas à la sélection.")
    # Patients transplanted after the cutoff have a profile but no output rows.
    # When all patients have tests, observed and expected counts must match.
    if patients_sans_test == 0 and observes != attendus:
        erreurs.append(f"Répartition observée {observes}, attendue {attendus}.")

    suivi_trop_court = 0
    for patient_id, groupe in historique.groupby("patient_id", sort=False):
        groupe = groupe.sort_values(TEST_DATE_COLUMN)
        greffe = pd.Timestamp(groupe[GRAFT_DATE_COLUMN].iloc[0])
        annees_observees = set(pd.to_datetime(groupe[TEST_DATE_COLUMN]).dt.year)
        annees_attendues = set(range(greffe.year, fin_suivi.year + 1))
        if annees_observees != annees_attendues:
            erreurs.append(f"{patient_id} n'a pas exactement un test par année de suivi.")
            break
        profil = groupe[PROFILE_COLUMN].iloc[0]
        nombre_tests = len(groupe)
        if nombre_tests < 2:
            suivi_trop_court += 1
            continue
        variables = [antigene for antigene in ANTIGENS if groupe[antigene].nunique() > 1]
        bas, haut = FLUCTUATING_ANTIGEN_COUNTS[profil]
        if not bas <= len(variables) <= haut:
            erreurs.append(
                f"{patient_id} ({profil}) fait varier {len(variables)} antigène(s), attendu {bas}-{haut}."
            )
            break
        if profil == "C":
            for antigene in variables:
                valeurs = [int(valeur) for valeur in groupe[antigene].tolist()]
                if max(valeurs) > C_HIGH_MAX or not serie_assez_variable(valeurs):
                    erreurs.append(f"{patient_id} : {antigene} ne suit pas le profil très fluctuant.")
                    break

    if erreurs:
        details = "\n".join(f"- {erreur}" for erreur in erreurs)
        raise RuntimeError(f"Contraintes non respectées :\n{details}")

    return {
        "tests_avant_greffe": tests_avant_greffe,
        "tests_apres_limite": tests_apres_limite,
        "doublons_patient_annee": doublons,
        "patients_sans_test": patients_sans_test,
        "suivi_trop_court": suivi_trop_court,
    }


def afficher_resume(
    patients: pd.DataFrame,
    historique: pd.DataFrame,
    controles: dict[str, int],
    source_total: int,
) -> None:
    traites = int(historique["patient_id"].nunique())
    tests = len(historique)
    moyenne = tests / traites if traites else 0
    profils = (
        historique.drop_duplicates("patient_id")[PROFILE_COLUMN].value_counts().reindex(["A", "B", "C"], fill_value=0)
    )

    print("Historique synthétique de tests sériques")
    print("Ces valeurs sont simulées pour une démonstration technique.")
    print("Elles ne constituent pas des résultats biologiques cliniques.")
    print()
    print(f"Patients dans le fichier source : {source_total}")
    print(f"Patients sélectionnés : {len(patients)}")
    print(f"Patients traités : {traites}")
    if controles["patients_sans_test"]:
        print(f"Patients sans test (greffe après {END_DATE}) : {controles['patients_sans_test']}")
    print(f"Tests générés : {tests}")
    print(f"Nombre moyen de tests par patient : {moyenne:.2f}")
    print()
    print("Répartition des patients par profil :")
    for profil, effectif in profils.items():
        part = 100 * effectif / traites if traites else 0
        print(f"  {profil} — {PROFILE_LABELS[profil]} : {int(effectif)} ({part:.1f} %)")
    if controles["suivi_trop_court"]:
        print(
            f"Patients avec un seul test, profil non observable dans le temps : "
            f"{controles['suivi_trop_court']}"
        )
    print()
    print(f"Résultats par antigène (positif si valeur >= {POSITIVITY_THRESHOLD}) :")
    for antigene in ANTIGENS:
        positifs = int((historique[antigene] >= POSITIVITY_THRESHOLD).sum())
        negatifs = int((historique[antigene] < POSITIVITY_THRESHOLD).sum())
        print(f"  {antigene} : {positifs} positifs, {negatifs} négatifs")
    print()
    print("Contraintes chronologiques : respectées")
    print(f"  tests avant la date de greffe : {controles['tests_avant_greffe']}")
    print(f"  tests après le {END_DATE} : {controles['tests_apres_limite']}")
    print(f"  doublons pour un même patient et une même année : {controles['doublons_patient_annee']}")
    print("Cohérence temporelle des profils : respectée")
    print(f"Fichier écrit : {OUTPUT_CSV}")


def main() -> None:
    fin_suivi = valider_configuration()
    source = pd.read_csv(SOURCE_CSV, usecols=[SOURCE_ID_COLUMN])
    patients = charger_patients()
    # One random stream, consumed in the order documented by generer_historique.
    rng = random.Random(RANDOM_SEED)
    historique = generer_historique(patients, fin_suivi, rng)
    controles = verifier(historique, patients, fin_suivi)
    historique.to_csv(OUTPUT_CSV, index=False)
    afficher_resume(patients, historique, controles, source_total=len(source))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(1)
