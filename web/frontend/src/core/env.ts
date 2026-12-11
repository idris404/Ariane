import { z } from 'zod'

// Only module reading process.env. All NEXT_PUBLIC_* values are public; no secrets here.
const envSchema = z.object({
  NEXT_PUBLIC_API_URL: z.union([z.url(), z.literal('/api/backend')]).default('http://localhost:8000'),
})

export const env = envSchema.parse({
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
})
