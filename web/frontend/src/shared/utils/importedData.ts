import { IMPORT_STORAGE_KEY, IMPORT_STORAGE_VALUE } from '../../constants/import'

// Small store for import completion. Until completion, no patient or queue request
// is made. It uses memory and sessionStorage; if storage is unavailable,
// in-memory state is sufficient.

function readStoredFlag(): boolean {
  try {
    return sessionStorage.getItem(IMPORT_STORAGE_KEY) === IMPORT_STORAGE_VALUE
  } catch {
    return false
  }
}

function writeStoredFlag(value: boolean): void {
  try {
    if (value) {
      sessionStorage.setItem(IMPORT_STORAGE_KEY, IMPORT_STORAGE_VALUE)
    } else {
      sessionStorage.removeItem(IMPORT_STORAGE_KEY)
    }
  } catch {
    // If storage is unavailable, in-memory state is authoritative.
  }
}

let imported = readStoredFlag()
const listeners = new Set<() => void>()

function setImported(value: boolean): void {
  if (imported === value) return
  imported = value
  writeStoredFlag(value)
  for (const listener of listeners) listener()
}

export const importedData = {
  subscribe(listener: () => void): () => void {
    listeners.add(listener)
    return () => {
      listeners.delete(listener)
    }
  },
  isImported: (): boolean => imported,
  // After analysis, data screens may request their data.
  markImported: (): void => setImported(true),
  // Logout clears health-like data before the next session.
  reset: (): void => setImported(false),
}
