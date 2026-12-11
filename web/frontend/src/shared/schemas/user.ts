import { z } from 'zod'

// GET /users/me output (backend/app/users/schemas.py: UserRead); no password or hash.
export const userSchema = z.object({
  id: z.uuid(),
  email: z.email(),
  is_active: z.boolean(),
  is_superuser: z.boolean(),
  is_verified: z.boolean(),
})

export type User = z.infer<typeof userSchema>
