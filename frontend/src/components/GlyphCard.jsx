import React from 'react'

const TYPE_COLORS = {
  uniliteral: 'border-emerald-500/40 hover:border-emerald-400/70',
  biliteral: 'border-sky-500/40 hover:border-sky-400/70',
  triliteral: 'border-violet-500/40 hover:border-violet-400/70',
  determinative: 'border-rose-500/40 hover:border-rose-400/70',
  ideogram: 'border-amber-500/40 hover:border-amber-400/70',
}

const TYPE_BADGES = {
  uniliteral: { label: '1', color: 'bg-emerald-500/20 text-emerald-300' },
  biliteral: { label: '2', color: 'bg-sky-500/20 text-sky-300' },
  triliteral: { label: '3', color: 'bg-violet-500/20 text-violet-300' },
  determinative: { label: 'D', color: 'bg-rose-500/20 text-rose-300' },
  ideogram: { label: 'I', color: 'bg-amber-500/20 text-amber-300' },
}

export default function GlyphCard({ glyph, onDragStart, onClick, size = 'normal', onBoard = false }) {
  const typeColor = TYPE_COLORS[glyph.type] || ''
  const badge = TYPE_BADGES[glyph.type]
  const isSmall = size === 'small'
  // Always assume font is supported — Noto Sans Egyptian Hieroglyphs / Segoe UI Historic
  // are loaded via Google Fonts. If missing, browser shows tofu which is acceptable.
  const fontSupported = true

  return (
    <div
      className={`glyph-card ${typeColor} ${onBoard ? 'on-board' : ''} ${
        isSmall ? 'w-14 h-14' : 'w-[72px] h-[72px]'
      } group overflow-hidden`}
      draggable={!onBoard}
      onDragStart={onDragStart ? (e) => onDragStart(e, glyph) : undefined}
      onClick={onClick ? () => onClick(glyph) : undefined}
      title={`${glyph.gardiner} — ${glyph.description}${glyph.transliteration ? ` (${glyph.transliteration})` : ''}`}
    >
      {fontSupported ? (
        <span
          className={`font-hieroglyph ${isSmall ? 'text-2xl' : 'text-3xl'} leading-none text-egypt-papyrus`}
        >
          {glyph.unicode}
        </span>
      ) : (
        /* Fallback: show Gardiner code styled nicely */
        <div className="flex flex-col items-center justify-center">
          <span className={`font-mono font-bold text-egypt-gold ${isSmall ? 'text-sm' : 'text-xs'}`}>
            {glyph.gardiner}
          </span>
          {!isSmall && (
            <span className="text-[8px] text-egypt-sand/40 mt-0.5 text-center leading-tight px-1">
              {glyph.description?.split(' ').slice(0, 2).join(' ')}
            </span>
          )}
        </div>
      )}

      {!isSmall && badge && (
        <span className={`absolute top-0.5 right-0.5 text-[8px] font-bold px-0.5 rounded ${badge.color}`}>
          {badge.label}
        </span>
      )}

      {!isSmall && glyph.transliteration && (
        <span className="absolute bottom-0 text-[8px] text-egypt-sand/60 font-mono">
          {glyph.transliteration}
        </span>
      )}

      {onBoard && (
        <button
          className="absolute -top-1.5 -right-1.5 w-4 h-4 rounded-full bg-red-600 text-white
                     text-[10px] leading-none flex items-center justify-center
                     opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-500"
          onClick={(e) => {
            e.stopPropagation()
            onClick && onClick(glyph)
          }}
        >
          x
        </button>
      )}
    </div>
  )
}
