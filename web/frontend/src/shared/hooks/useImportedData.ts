import { useSyncExternalStore } from 'react'

import { importedData } from '../utils/importedData'

// `true` after import; before then, data screens stay empty and make no requests.
export function useImportedData(): boolean {
  return useSyncExternalStore(importedData.subscribe, importedData.isImported)
}
