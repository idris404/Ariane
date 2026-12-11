import { z } from 'zod'

import { TO_CONSULT_ERRORS } from '../../constants/to-consult'
import type { SerumEvolution } from '../../shared/schemas/serum'

export function consultErrorMessage(error: unknown): string {
  return error instanceof z.ZodError ? TO_CONSULT_ERRORS.invalid : TO_CONSULT_ERRORS.queue
}

// Profile C label comes from the server response; `null` means no profile.
export function profileLabel(evolution: SerumEvolution): string | null {
  if (evolution.profile === null) return null
  return evolution.label === null
    ? `Profil ${evolution.profile}`
    : `Profil ${evolution.profile} · ${evolution.label}`
}

// ID of a table row's serum-test detail row.
export function detailsRowId(rowId: string): string {
  return `consult-details-${rowId}`
}
