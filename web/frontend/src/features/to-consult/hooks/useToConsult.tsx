import { functionalUpdate } from '@tanstack/react-table'
import {
  getCoreRowModel,
  useLegacyTable,
  type LegacyColumnDef,
} from '@tanstack/react-table/legacy'
import { parseAsInteger, useQueryState } from 'nuqs'
import { useCallback, useEffect, useMemo, useState } from 'react'

import {
  ACTIONS_COLUMN_ID,
  CONSULT_PAGE_SIZE,
  CONSULT_PANELS,
  FIRST_PAGE,
  type ConsultPanel,
} from '../../../constants/to-consult'
import { useConsultQueue } from '../../../shared/hooks/useConsultQueue'
import { useImportedData } from '../../../shared/hooks/useImportedData'
import { toPatientCase, type PatientCase } from '../../../shared/utils/cases'
import { ActionsCell, EventsCell, PatientCell, ProfileCell } from '../components/ConsultCells'
import { consultErrorMessage, detailsRowId } from '../utils'

// Consultation table pagination runs on the server and persists in the URL (`?page=`),
// so returning from a record restores the page. Each row opens one detail panel
// for serum tests or events at a time.
export function useToConsult() {
  const [pageParam, setPageParam] = useQueryState('page', parseAsInteger.withDefault(FIRST_PAGE))
  const page = Math.max(FIRST_PAGE, pageParam)
  const [panels, setPanels] = useState<Record<string, ConsultPanel>>({})
  const [today] = useState(() => new Date())
  const queue = useConsultQueue(page, CONSULT_PAGE_SIZE)
  const isImported = useImportedData()

  // Toggle the requested panel under a row; another panel replaces it.
  const togglePanel = useCallback((rowId: string, panel: ConsultPanel) => {
    setPanels((current) => {
      const next = { ...current }
      if (current[rowId] === panel) {
        delete next[rowId]
      } else {
        next[rowId] = panel
      }
      return next
    })
  }, [])

  const columns = useMemo<LegacyColumnDef<PatientCase>[]>(
    () => [
      { id: 'patient', header: 'Patient', cell: ({ row }) => <PatientCell item={row.original} /> },
      {
        id: 'profile',
        header: 'Profil sérique',
        cell: ({ row }) => <ProfileCell evolution={row.original.evolution} />,
      },
      {
        id: 'events',
        header: 'Événements',
        cell: ({ row }) => (
          <EventsCell
            item={row.original}
            open={panels[row.id] === CONSULT_PANELS.events}
            detailsId={detailsRowId(row.id)}
            onToggle={() => togglePanel(row.id, CONSULT_PANELS.events)}
          />
        ),
      },
      {
        id: ACTIONS_COLUMN_ID,
        header: 'Actions',
        cell: ({ row }) => (
          <ActionsCell
            item={row.original}
            expanded={panels[row.id] === CONSULT_PANELS.tests}
            detailsId={detailsRowId(row.id)}
            onToggle={() => togglePanel(row.id, CONSULT_PANELS.tests)}
          />
        ),
      },
    ],
    [panels, togglePanel],
  )

  const cases = useMemo(
    () => (queue.data?.items ?? []).map((item) => toPatientCase(item, today)),
    [queue.data, today],
  )
  const total = queue.data?.total ?? 0
  const pageCount = Math.max(FIRST_PAGE, Math.ceil(total / CONSULT_PAGE_SIZE))

  // An out-of-range URL page falls back to the last page.
  useEffect(() => {
    if (total > 0 && page > pageCount) {
      void setPageParam(pageCount)
    }
  }, [total, page, pageCount, setPageParam])

  const table = useLegacyTable({
    data: cases,
    columns,
    getCoreRowModel: getCoreRowModel(),
    manualPagination: true,
    rowCount: total,
    getRowId: (row) => row.id,
    state: { pagination: { pageIndex: page - 1, pageSize: CONSULT_PAGE_SIZE } },
    onPaginationChange: (updater) => {
      const next = functionalUpdate(updater, { pageIndex: page - 1, pageSize: CONSULT_PAGE_SIZE })
      setPanels({})
      void setPageParam(next.pageIndex + 1)
    },
  })

  return {
    table,
    panels,
    isImported,
    total,
    page,
    isLoading: queue.isLoading,
    errorMessage: queue.isError ? consultErrorMessage(queue.error) : null,
  }
}
