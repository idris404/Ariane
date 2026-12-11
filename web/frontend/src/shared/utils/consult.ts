import { API_ENDPOINTS } from '../../constants/api'
import { consultQueueSchema, type ConsultQueue } from '../schemas/consultQueue'
import { apiFetch } from './api'

// Validate each consultation queue page; a contract mismatch is an error.
export async function fetchConsultQueue(page: number, pageSize: number): Promise<ConsultQueue> {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  const response = await apiFetch(`${API_ENDPOINTS.consultQueue}?${params.toString()}`)
  return consultQueueSchema.parse(await response.json())
}
