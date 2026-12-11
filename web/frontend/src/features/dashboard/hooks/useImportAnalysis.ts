import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'

import { MOCK_IMPORT, PERCENT_MAX } from '../../../constants/import'
import { ROUTES } from '../../../constants/routes'
import { importedData } from '../../../shared/utils/importedData'
import { analysisProgress } from '../utils'

// Simulated analysis advances progress over `analysis.durationMs`,
// then redirects to the signing page. Unmounting the dialog cancels analysis
// without redirecting.
export function useImportAnalysis() {
  const router = useRouter()
  const [progress, setProgress] = useState(0)

  useEffect(() => {
    const startedAt = performance.now()
    let frame = 0

    function tick() {
      const elapsed = performance.now() - startedAt
      setProgress(analysisProgress(elapsed))
      if (elapsed >= MOCK_IMPORT.analysis.durationMs) {
        // The signing page can now request data.
        importedData.markImported()
        router.push(ROUTES.toSign)
        return
      }
      frame = requestAnimationFrame(tick)
    }

    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [router])

  const total = MOCK_IMPORT.detectedPatients
  return {
    percent: Math.round(progress * PERCENT_MAX),
    processed: Math.floor(progress * total),
    total,
  }
}
