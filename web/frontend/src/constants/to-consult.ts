export const consultKeys = {
  all: ['consultations'] as const,
  queue: (page: number, pageSize: number) => ['consultations', 'queue', page, pageSize] as const,
}

// Consultation cases per page (server maximum: backend/app/constants/pagination.py).
export const CONSULT_PAGE_SIZE = 5
// The sidebar reads only the total; a single-case page suffices.
export const CONSULT_COUNT_PAGE_SIZE = 1
export const FIRST_PAGE = 1

// ID of the right-aligned button column.
export const ACTIONS_COLUMN_ID = 'actions'

// Expanded panel below a table row: one at a time per row (serum tests or
// history events).
export const CONSULT_PANELS = { tests: 'tests', events: 'events' } as const
export type ConsultPanel = (typeof CONSULT_PANELS)[keyof typeof CONSULT_PANELS]

export const TO_CONSULT_ERRORS = {
  queue: 'La liste des cas à consulter est indisponible pour le moment.',
  invalid: 'La réponse du serveur est invalide.',
} as const
