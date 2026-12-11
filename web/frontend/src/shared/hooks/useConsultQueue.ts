import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { consultKeys } from '../../constants/to-consult'
import { fetchConsultQueue } from '../utils/consult'
import { useImportedData } from './useImportedData'

// Shared query: the consultation page reads cases; the sidebar reads only the total.
export function useConsultQueue(page: number, pageSize: number) {
  const isImported = useImportedData()
  return useQuery({
    queryKey: consultKeys.queue(page, pageSize),
    queryFn: () => fetchConsultQueue(page, pageSize),
    placeholderData: keepPreviousData,
    enabled: isImported,
  })
}
