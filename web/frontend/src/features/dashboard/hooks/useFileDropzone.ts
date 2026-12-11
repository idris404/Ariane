import { useRef, useState, type ChangeEvent, type DragEvent } from 'react'

// Drop zone interaction: drag hover and native file picker.
// Pass received files to `onFiles` without validating them here.
export function useFileDropzone(onFiles: (files: File[]) => void) {
  const [isDragging, setIsDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  function openPicker() {
    inputRef.current?.click()
  }

  function onInputChange(event: ChangeEvent<HTMLInputElement>) {
    onFiles(Array.from(event.target.files ?? []))
    // Allow selecting the same file again after going back.
    event.target.value = ''
  }

  const dropzoneHandlers = {
    onDragEnter(event: DragEvent<HTMLElement>) {
      event.preventDefault()
      setIsDragging(true)
    },
    onDragOver(event: DragEvent<HTMLElement>) {
      event.preventDefault()
      event.dataTransfer.dropEffect = 'copy'
    },
    onDragLeave(event: DragEvent<HTMLElement>) {
      // Entering a child triggers `dragleave`; keep the drop zone hovered.
      if (event.relatedTarget instanceof Node && event.currentTarget.contains(event.relatedTarget)) {
        return
      }
      setIsDragging(false)
    },
    onDrop(event: DragEvent<HTMLElement>) {
      event.preventDefault()
      setIsDragging(false)
      onFiles(Array.from(event.dataTransfer.files))
    },
  }

  return { isDragging, inputRef, openPicker, onInputChange, dropzoneHandlers }
}
