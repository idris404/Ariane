import { z } from 'zod'

import { serumEvolutionSchema } from './serum'

// Synthetic `PatientRead.history` event; no derived medical interpretation.
export const historyEventSchema = z.object({
  id: z.uuid(),
  title: z.string(),
  detail: z.string(),
  occurred_on: z.iso.date(),
})

// Server `PatientRead`, limited to fields used by the signing and consultation
// queues.
export const patientCaseSchema = z.object({
  id: z.uuid(),
  patient_id: z.string(),
  firstname: z.string(),
  lastname: z.string(),
  birth: z.iso.date().nullable(),
  history: z.array(historyEventSchema),
  serum_evolution: serumEvolutionSchema,
})

export type PatientCaseResponse = z.infer<typeof patientCaseSchema>
