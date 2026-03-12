import React, { useState, useEffect, useMemo } from 'react'
import GlyphCard from './GlyphCard'
import { fetchGlyphs } from '../services/api'

const TYPE_FILTERS = [
  { key: 'all', label: 'All' },
  { key: 'uniliteral', label: 'Alphabet' },
  { key: 'biliteral', label: 'Biliteral' },
  { key: 'triliteral', label: 'Triliteral' },
  { key: 'determinative', label: 'Determinative' },
  { key: 'ideogram', label: 'Ideogram' },
]

export default function SymbolGrid({ onDragStart, onGlyphClick }) {
  const [glyphs, setGlyphs] = useState([])
  const [typeFilter, setTypeFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchGlyphs()
      .then((data) => {
        setGlyphs(data.glyphs || [])
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  const filtered = useMemo(() => {
    let result = glyphs
    if (typeFilter !== 'all') {
      result = result.filter((g) => g.type === typeFilter)
    }
    if (search.trim()) {
      const q = search.toLowerCase()
      result = result.filter(
        (g) =>
          (g.description || '').toLowerCase().includes(q) ||
          (g.meaning || '').toLowerCase().includes(q) ||
          (g.transliteration || '').toLowerCase().includes(q) ||
          (g.gardiner || '').toLowerCase().includes(q)
      )
    }
    return result
  }, [glyphs, typeFilter, search])

  return (
    <div className="panel flex flex-col h-full">
      <h2 className="font-display text-egypt-gold text-lg font-semibold mb-3">
        Symbol Library
      </h2>

      {/* Search */}
      <input
        type="text"
        placeholder="Search glyphs..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="w-full px-3 py-2 mb-3 rounded-lg bg-egypt-blue-dark/60 border border-egypt-gold-dim/20
                   text-egypt-papyrus placeholder:text-egypt-sand/30 text-sm
                   focus:outline-none focus:border-egypt-gold/50"
      />

      {/* Type filters */}
      <div className="flex flex-wrap gap-1.5 mb-3">
        {TYPE_FILTERS.map((f) => (
          <button
            key={f.key}
            className={`category-chip ${typeFilter === f.key ? 'active' : ''}`}
            onClick={() => setTypeFilter(f.key)}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* Count */}
      <p className="text-egypt-sand/40 text-xs mb-2">
        {filtered.length} glyph{filtered.length !== 1 ? 's' : ''}
      </p>

      {/* Grid */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden pr-1">
        {loading ? (
          <div className="flex items-center justify-center h-32">
            <div className="w-8 h-8 border-2 border-egypt-gold/30 border-t-egypt-gold rounded-full animate-spin" />
          </div>
        ) : (
          <div className="flex flex-wrap gap-1.5">
            {filtered.map((glyph) => (
              <GlyphCard
                key={glyph.id}
                glyph={glyph}
                onDragStart={onDragStart}
                onClick={onGlyphClick}
                size="normal"
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
