import { useState, useCallback, useRef } from 'react'

export function useDragDrop() {
  const [boardGlyphs, setBoardGlyphs] = useState([])
  const [dragOverBoard, setDragOverBoard] = useState(false)
  const dragItem = useRef(null)

  const handleDragStart = useCallback((e, glyph) => {
    dragItem.current = glyph
    e.dataTransfer.setData('text/plain', JSON.stringify(glyph))
    e.dataTransfer.effectAllowed = 'copy'

    // Create a custom drag image
    const el = e.target.cloneNode(true)
    el.style.position = 'absolute'
    el.style.top = '-1000px'
    el.style.opacity = '0.8'
    document.body.appendChild(el)
    e.dataTransfer.setDragImage(el, 30, 30)
    setTimeout(() => document.body.removeChild(el), 0)
  }, [])

  const handleDragOver = useCallback((e) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'copy'
    setDragOverBoard(true)
  }, [])

  const handleDragLeave = useCallback(() => {
    setDragOverBoard(false)
  }, [])

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    setDragOverBoard(false)

    try {
      const data = e.dataTransfer.getData('text/plain')
      const glyph = data ? JSON.parse(data) : dragItem.current
      if (glyph) {
        setBoardGlyphs((prev) => [...prev, { ...glyph, instanceId: Date.now() + Math.random() }])
      }
    } catch {
      // Fallback to the ref if dataTransfer parsing fails
      if (dragItem.current) {
        setBoardGlyphs((prev) => [...prev, { ...dragItem.current, instanceId: Date.now() + Math.random() }])
      }
    }
  }, [])

  const addGlyph = useCallback((glyph) => {
    setBoardGlyphs((prev) => [...prev, { ...glyph, instanceId: Date.now() + Math.random() }])
  }, [])

  const removeGlyph = useCallback((instanceId) => {
    setBoardGlyphs((prev) => prev.filter((g) => g.instanceId !== instanceId))
  }, [])

  const clearBoard = useCallback(() => {
    setBoardGlyphs([])
  }, [])

  const reorderGlyphs = useCallback((fromIndex, toIndex) => {
    setBoardGlyphs((prev) => {
      const updated = [...prev]
      const [moved] = updated.splice(fromIndex, 1)
      updated.splice(toIndex, 0, moved)
      return updated
    })
  }, [])

  return {
    boardGlyphs,
    setBoardGlyphs,
    dragOverBoard,
    handleDragStart,
    handleDragOver,
    handleDragLeave,
    handleDrop,
    addGlyph,
    removeGlyph,
    clearBoard,
    reorderGlyphs,
  }
}
