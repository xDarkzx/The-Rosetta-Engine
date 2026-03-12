import React, { useState } from 'react'
import { translateText } from '../services/api'

export default function TextInput({ onTranslation }) {
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleTranslate = async () => {
    if (!text.trim()) return
    setLoading(true)
    setError(null)

    try {
      const result = await translateText(text)
      onTranslation(result)
    } catch (err) {
      setError('Translation failed. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleTranslate()
    }
  }

  return (
    <div className="panel">
      <h2 className="font-display text-egypt-gold text-lg font-semibold mb-3">
        English to Hieroglyphs
      </h2>

      <div className="flex gap-2">
        <input
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder='Try "sun god" or "life and truth"...'
          className="flex-1 px-3 py-2.5 rounded-lg bg-egypt-blue-dark/60 border border-egypt-gold-dim/20
                     text-egypt-papyrus placeholder:text-egypt-sand/30 text-sm
                     focus:outline-none focus:border-egypt-gold/50"
        />
        <button
          onClick={handleTranslate}
          disabled={loading || !text.trim()}
          className="btn-egyptian text-sm"
        >
          {loading ? (
            <span className="inline-flex items-center gap-2">
              <span className="w-4 h-4 border-2 border-egypt-blue-dark/30 border-t-egypt-blue-dark rounded-full animate-spin" />
              Translating
            </span>
          ) : (
            'Translate'
          )}
        </button>
      </div>

      {error && (
        <p className="text-red-400 text-xs mt-2">{error}</p>
      )}
    </div>
  )
}
