import React, { useRef, useState } from 'react'
import GlyphCard from './GlyphCard'

export default function CartoucheBoard({
  glyphs,
  onRemove,
  onReorder,
  onClear,
  dragOverBoard,
  onDragOver,
  onDragLeave,
  onDrop,
}) {
  const [dragIndex, setDragIndex] = useState(null)
  const [dropIndex, setDropIndex] = useState(null)

  const handleBoardDragStart = (e, index) => {
    setDragIndex(index)
    e.dataTransfer.effectAllowed = 'move'
  }

  const handleBoardDragOver = (e, index) => {
    e.preventDefault()
    if (dragIndex !== null && dragIndex !== index) {
      setDropIndex(index)
    }
  }

  const handleBoardDrop = (e, index) => {
    e.preventDefault()
    if (dragIndex !== null && dragIndex !== index) {
      e.stopPropagation()
      onReorder(dragIndex, index)
      setDragIndex(null)
    }
    // If dragIndex is null, this is an external drop (from SymbolGrid).
    // Don't stopPropagation — let it bubble to the parent onDrop handler.
    setDropIndex(null)
  }

  const handleBoardDragEnd = () => {
    setDragIndex(null)
    setDropIndex(null)
  }

  const transliteration = glyphs
    .filter((g) => g.transliteration)
    .map((g) => g.transliteration)
    .join('-')

  return (
    <div className="panel flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <h2 className="font-display text-egypt-gold text-lg font-semibold">
          Cartouche Board
        </h2>
        {glyphs.length > 0 && (
          <button
            onClick={onClear}
            className="text-xs text-egypt-sand/40 hover:text-red-400 transition-colors"
          >
            Clear all
          </button>
        )}
      </div>

      {/* Drop zone */}
      <div
        className={`cartouche min-h-[140px] ${dragOverBoard ? 'drop-zone-active' : ''}`}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onDrop={onDrop}
      >
        {glyphs.length === 0 ? (
          <p className="text-egypt-sand/30 text-sm font-display italic">
            Drag hieroglyphs here to build words
          </p>
        ) : (
          <div className="flex flex-wrap items-center justify-center gap-2">
            {glyphs.map((glyph, index) => (
              <div
                key={glyph.instanceId}
                draggable
                onDragStart={(e) => handleBoardDragStart(e, index)}
                onDragOver={(e) => handleBoardDragOver(e, index)}
                onDrop={(e) => handleBoardDrop(e, index)}
                onDragEnd={handleBoardDragEnd}
                className={`transition-transform ${
                  dropIndex === index ? 'scale-110 border-egypt-gold' : ''
                } ${dragIndex === index ? 'opacity-40' : ''}`}
              >
                <GlyphCard
                  glyph={glyph}
                  size="small"
                  onBoard
                  onClick={() => onRemove(glyph.instanceId)}
                />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Transliteration display */}
      {transliteration && (
        <div className="mt-3 text-center">
          <span className="text-egypt-sand/50 text-xs uppercase tracking-wider">
            Transliteration
          </span>
          <p className="text-egypt-gold-bright font-mono text-lg mt-0.5">
            {transliteration}
          </p>
        </div>
      )}
    </div>
  )
}
