import React, { useState, useEffect } from 'react'
import { fetchWords, fetchRandomWord, fetchWordCategories, fetchRandomSentence } from '../services/api'

const CATEGORY_LABELS = {
  all: 'All',
  magic: 'Magic & Spells',
  wealth: 'Gold & Wealth',
  pyramid_texts: 'Pyramids',
  tomb_inscriptions: 'Tombs',
  temple_inscriptions: 'Temples',
  book_of_dead: 'Book of Dead',
  pyramid_spells: 'Spells',
  royal_titles: 'Royal Names',
  daily_life: 'Daily Life',
  gods: 'Gods',
  names: 'Famous Names',
  titles: 'Titles',
  concepts: 'Concepts',
  religion: 'Religion',
  places: 'Places',
  nature: 'Nature',
  body: 'Body',
  actions: 'Actions',
  time: 'Time',
  writing: 'Writing',
}

export default function WordGenerator({ onLoadWord }) {
  const [words, setWords] = useState([])
  const [categories, setCategories] = useState([])
  const [activeCategory, setActiveCategory] = useState('all')
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState(true)

  useEffect(() => {
    Promise.all([fetchWords(), fetchWordCategories()])
      .then(([wordsData, catData]) => {
        setWords(wordsData.words || [])
        setCategories(catData.categories || [])
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  const handleCategoryChange = async (cat) => {
    setActiveCategory(cat)
    setLoading(true)
    try {
      const data = await fetchWords(cat === 'all' ? undefined : cat)
      setWords(data.words || [])
    } catch { /* ignore */ }
    setLoading(false)
  }

  const handleRandomWord = async () => {
    try {
      const data = await fetchRandomWord(
        activeCategory === 'all' ? undefined : activeCategory
      )
      if (data.words?.[0]) {
        onLoadWord(data.words[0])
      }
    } catch { /* ignore */ }
  }

  const handleRandomSentence = async () => {
    try {
      const data = await fetchRandomSentence()
      if (data) {
        onLoadWord({
          english: data.english,
          transliteration: data.transliteration,
          pronunciation: data.pronunciation,
          glyphs: data.glyphs || [],
          glyph_ids: data.glyph_ids || [],
          category: data.category,
          notes: `Sentence category: ${data.category}`,
        })
      }
    } catch { /* ignore */ }
  }

  const handleWordClick = (word) => {
    onLoadWord(word)
  }

  return (
    <div className="panel">
      <div className="flex items-center justify-between mb-3">
        <h2 className="font-display text-egypt-gold text-lg font-semibold">
          Egyptian Phrases
        </h2>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-egypt-sand/40 hover:text-egypt-gold text-xs transition-colors"
        >
          {expanded ? 'Collapse' : 'Expand'}
        </button>
      </div>

      {expanded && (
        <>
          {/* Random buttons */}
          <div className="flex gap-2 mb-3">
            <button
              onClick={handleRandomWord}
              className="btn-egyptian flex-1 text-sm flex items-center justify-center gap-2"
            >
              <DiceIcon />
              Random Word
            </button>
            <button
              onClick={handleRandomSentence}
              className="btn-egyptian flex-1 text-sm flex items-center justify-center gap-2"
            >
              <ScrollIcon />
              Random Sentence
            </button>
          </div>

          {/* Category filters */}
          <div className="flex flex-wrap gap-1.5 mb-3">
            <button
              className={`category-chip ${activeCategory === 'all' ? 'active' : ''}`}
              onClick={() => handleCategoryChange('all')}
            >
              All
            </button>
            {categories.map((cat) => (
              <button
                key={cat}
                className={`category-chip ${activeCategory === cat ? 'active' : ''}`}
                onClick={() => handleCategoryChange(cat)}
              >
                {CATEGORY_LABELS[cat] || cat}
              </button>
            ))}
          </div>

          {/* Word list */}
          <div className="max-h-[500px] overflow-y-auto space-y-1.5">
            {loading ? (
              <div className="flex items-center justify-center h-16">
                <div className="w-5 h-5 border-2 border-egypt-gold/30 border-t-egypt-gold rounded-full animate-spin" />
              </div>
            ) : words.length === 0 ? (
              <p className="text-egypt-sand/30 text-sm italic text-center py-4">No words found</p>
            ) : (
              words.map((word) => (
                <button
                  key={word.id}
                  onClick={() => handleWordClick(word)}
                  className="w-full text-left px-3 py-2 rounded-lg
                             bg-egypt-blue-dark/40 border border-egypt-gold-dim/15
                             hover:border-egypt-gold/40 hover:bg-egypt-blue-dark/60
                             transition-all duration-200 group"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        {/* Hieroglyphs preview */}
                        <span className="font-hieroglyph text-lg shrink-0">
                          {(word.glyphs || []).map((g) => g.unicode).join('')}
                        </span>
                        <span className="text-egypt-papyrus text-sm truncate">
                          {word.english}
                        </span>
                      </div>
                      <div className="flex items-center gap-2 mt-0.5">
                        <span className="text-egypt-gold-bright/70 font-mono text-xs">
                          {word.transliteration}
                        </span>
                        <span className="text-egypt-sand/30 text-[10px]">
                          /{word.pronunciation}/
                        </span>
                      </div>
                    </div>
                    <span className="text-egypt-gold/0 group-hover:text-egypt-gold/60 transition-colors text-lg ml-2">
                      +
                    </span>
                  </div>
                  {word.notes && (
                    <p className="text-egypt-sand/25 text-[10px] mt-1 leading-tight line-clamp-2">
                      {word.notes}
                    </p>
                  )}
                </button>
              ))
            )}
          </div>
        </>
      )}
    </div>
  )
}

function DiceIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="2" width="20" height="20" rx="3" />
      <circle cx="8" cy="8" r="1.5" fill="currentColor" />
      <circle cx="16" cy="8" r="1.5" fill="currentColor" />
      <circle cx="8" cy="16" r="1.5" fill="currentColor" />
      <circle cx="16" cy="16" r="1.5" fill="currentColor" />
      <circle cx="12" cy="12" r="1.5" fill="currentColor" />
    </svg>
  )
}

function ScrollIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M8 21h12a2 2 0 002-2v-2H10v2a2 2 0 01-2 2z" />
      <path d="M6 3a2 2 0 00-2 2v14a2 2 0 002 2h2V5a2 2 0 00-2-2z" />
      <path d="M8 3h12a2 2 0 012 2v12H8V3z" />
      <line x1="12" y1="7" x2="18" y2="7" />
      <line x1="12" y1="11" x2="18" y2="11" />
    </svg>
  )
}
