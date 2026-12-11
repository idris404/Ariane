import { useQuery } from '@tanstack/react-query'

import { API_ENDPOINTS } from '../../constants/api'
import { signKeys } from '../../constants/to-sign'
import { signQueueSchema, type SignQueue } from '../schemas/signQueue'
import { apiFetch } from '../utils/api'
import { useImportedData } from './useImportedData'

async function fetchSignQueue(): Promise<SignQueue> {
  const response = await apiFetch(API_ENDPOINTS.signQueue)
  return signQueueSchema.parse(await response.json())
}

// Shared query: the sidebar shows `remaining`; the signing page shows cases.
export function useSignQueue() {
  const isImported = useImportedData()
  return useQuery({ queryKey: signKeys.queue, queryFn: fetchSignQueue, enabled: isImported })
}
