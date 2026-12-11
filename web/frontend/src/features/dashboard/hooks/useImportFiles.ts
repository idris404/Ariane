import { useEffect, useState } from 'react'

import { MOCK_IMPORT } from '../../../constants/import'
import {
  describeRejectedFiles,
  formatDetectedPatients,
  mergeImportEntries,
  splitImportFiles,
  toImportRow,
  type ImportEntry,
} from '../utils'

// idle: waiting for files; loading: simulated loading; detected: patients detected;
// analyzing: simulated analysis that redirects to the signing page when complete.
export type ImportPhase = 'idle' | 'loading' | 'detected' | 'analyzing'

// Selected or dropped import documents are neither read nor sent to the server.
// Patient detection is simulated (`MOCK_IMPORT`); state lives in the component and
// disappears when the dialog closes.
export function useImportFiles() {
  const [entries, setEntries] = useState<ImportEntry[]>([])
  const [rejectedNames, setRejectedNames] = useState<string[]>([])
  const [phase, setPhase] = useState<ImportPhase>('idle')

  useEffect(() => {
    if (phase !== 'loading') {
      return
    }
    const timer = window.setTimeout(() => setPhase('detected'), MOCK_IMPORT.loadingMs)
    return () => window.clearTimeout(timer)
  }, [phase])

  function addFiles(incoming: readonly File[]) {
    const { accepted, rejected } = splitImportFiles(incoming)
    setRejectedNames(rejected.map((file) => file.name))
    if (accepted.length === 0) {
      return
    }
    setEntries((current) => mergeImportEntries(current, accepted))
    setPhase('loading')
  }

  function startAnalysis() {
    setPhase('analyzing')
  }

  function reset() {
    setEntries([])
    setRejectedNames([])
    setPhase('idle')
  }

  return {
    phase,
    rows: entries.map(toImportRow),
    rejectedMessage: describeRejectedFiles(rejectedNames),
    detectedLabel: formatDetectedPatients(MOCK_IMPORT.detectedPatients),
    addFiles,
    startAnalysis,
    reset,
  }
}
