// Accepted import document formats are checked by extension.
// MIME type is unreliable; Windows may report .csv as `application/vnd.ms-excel`.
export const IMPORT_ACCEPTED_EXTENSIONS = ['csv', 'pdf', 'json', 'docx', 'xlsx'] as const

export type ImportExtension = (typeof IMPORT_ACCEPTED_EXTENSIONS)[number]

// Value of the file input's `accept` attribute: `.csv,.pdf,…`.
export const IMPORT_ACCEPT_ATTRIBUTE = IMPORT_ACCEPTED_EXTENSIONS.map(
  (extension) => `.${extension}`,
).join(',')

// Readable format labels: CSV, PDF, JSON, DOCX, XLSX.
export const IMPORT_FORMATS_LABEL = IMPORT_ACCEPTED_EXTENSIONS.map((extension) =>
  extension.toUpperCase(),
).join(', ')

// Display French-formatted numbers and file sizes in base-1024 units.
export const IMPORT_LOCALE = 'fr-FR'
export const FILE_SIZE_UNITS = ['o', 'Ko', 'Mo', 'Go'] as const
export const FILE_SIZE_STEP = 1024
export const FILE_SIZE_MAX_FRACTION_DIGITS = 1

// Simulated values: the demo does not read file contents or have an import endpoint.
// The Lymfip result format is undefined. Detected count and loading and analysis
// durations are fixed and independent of real data.
export const MOCK_IMPORT = {
  detectedPatients: 1000,
  loadingMs: 2500,
  // Analysis progress starts slowly and then accelerates. It reaches
  // `slowUntilProgress` (50%) at `slowUntilTimeShare` (70%) of the duration,
  // then completes the remaining 50% in the final 30% of the time.
  analysis: {
    durationMs: 3000,
    slowUntilProgress: 0.5,
    slowUntilTimeShare: 0.7,
  },
} as const

export const PERCENT_MAX = 100

// Patient and queue data is requested from the server only after
// import finishes. The flag lives in tab sessionStorage, so reload keeps
// the data while a new visit starts with an empty screen.
export const IMPORT_STORAGE_KEY = 'ariane.data-imported'
export const IMPORT_STORAGE_VALUE = 'true'

// Empty state shared by all three data screens before import.
export const IMPORT_EMPTY = {
  title: 'Aucune donnée chargée.',
  hint: 'Importez un fichier depuis « Les dossiers », puis lancez l’analyse pour charger les données.',
} as const

export const IMPORT_MESSAGES = {
  rejectedSingle: 'Format non pris en charge :',
  rejectedMultiple: 'Formats non pris en charge :',
  acceptedFormats: 'Formats acceptés :',
  analysisNeedsFile: 'Déposez un fichier pour lancer l’analyse',
  analysisRunning: 'Analyse en cours…',
  analysisProgressLabel: 'Progression de l’analyse',
  analysisProcessed: 'patients analysés',
  analysisSimulatedNotice: 'Analyse simulée : le contenu des fichiers n’est pas lu.',
  loading: 'Chargement des données…',
  loadingDetail: 'Détection des patients en cours',
  detectedSingle: 'patient détecté',
  detectedMultiple: 'patients détectés',
  simulatedBadge: 'Valeur simulée',
  simulatedNotice:
    'Détection simulée : ce démonstrateur n’analyse pas le contenu des fichiers.',
  localOnly:
    'Les fichiers restent dans ce navigateur : ils ne sont pas envoyés au serveur dans ce démonstrateur.',
} as const
