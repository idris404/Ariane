import { CONSULT_COUNT_PAGE_SIZE, FIRST_PAGE } from '../../constants/to-consult'
import { useConsultQueue } from './useConsultQueue'

// Sidebar consultation count; `undefined` until the total is known.
export function useConsultCount(): number | undefined {
  return useConsultQueue(FIRST_PAGE, CONSULT_COUNT_PAGE_SIZE).data?.total
}
