import React, { useEffect, useState } from 'react'
import { analyzeGlyphs } from '../services/api'

export default function MeaningPanel({ boardGlyphs, translationResult }) {
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (boardGlyphs.length === 0) {
      setAnalysis(null)
      return
    }

    const timer = setTimeout(async () => {
      setLoading(true)
      try {
        const ids = boardGlyphs.map((g) => g.id)
        const translit = boardGlyphs
          .filter((g) => g.transliteration)
          .map((g) => g.transliteration)
          .join('-')
        const result = await analyzeGlyphs(ids, translit)
        setAnalysis(result)
      } catch {
        // Backend might not be running
      } finally {
        setLoading(false)
      }
    }, 500) // Debounce

    return () => clearTimeout(timer)
  }, [boardGlyphs])

  const hasContent = analysis || translationResult

  return (
    <div className="panel">
      <h2 className="font-display text-egypt-gold text-lg font-semibold mb-3">
        Meaning
      </h2>

      {loading && (
        <div className="flex items-center gap-2 text-egypt-sand/50 text-sm">
          <span className="w-4 h-4 border-2 border-egypt-gold/30 border-t-egypt-gold rounded-full animate-spin" />
          Analyzing...
        </div>
      )}

      {!loading && !hasContent && (
        <p className="text-egypt-sand/30 text-sm italic">
          Add hieroglyphs to the board to see their meaning
        </p>
      )}

      {/* Translation result */}
      {translationResult && (
        <div className="mb-4 space-y-2">
          <div className="flex items-start gap-2">
            <span className="text-egypt-gold text-xs uppercase tracking-wider mt-0.5 shrink-0">Input:</span>
            <span className="text-egypt-papyrus text-sm break-words">{translationResult.input}</span>
          </div>
          {translationResult.transliteration && (
            <div className="flex items-start gap-2">
              <span className="text-egypt-gold text-xs uppercase tracking-wider mt-0.5 shrink-0">Translit:</span>
              <span className="text-egypt-gold-bright font-mono text-sm break-all">{translationResult.transliteration}</span>
            </div>
          )}
          {translationResult.pronunciation && (
            <div className="flex items-start gap-2">
              <span className="text-egypt-gold text-xs uppercase tracking-wider mt-0.5 shrink-0">Sounds:</span>
              <span className="text-egypt-papyrus font-mono text-sm italic">/{translationResult.pronunciation}/</span>
            </div>
          )}
          {translationResult.notes && (
            <div className="mt-2 p-2 rounded-lg bg-egypt-blue-dark/40 border border-egypt-gold-dim/10">
              <p className="text-egypt-sand/50 text-xs leading-relaxed">{translationResult.notes}</p>
            </div>
          )}
          {translationResult.unmatched_words?.length > 0 && (
            <div className="flex items-start gap-2">
              <span className="text-amber-500 text-xs uppercase tracking-wider mt-0.5 shrink-0">Unknown:</span>
              <span className="text-amber-300 text-sm">{translationResult.unmatched_words.join(', ')}</span>
            </div>
          )}
          {translationResult.ai_translation && (
            <div className="flex items-start gap-2">
              <span className="text-egypt-turquoise text-xs uppercase tracking-wider mt-0.5 shrink-0">AI:</span>
              <span className="text-egypt-turquoise text-sm">{translationResult.ai_translation}</span>
            </div>
          )}
        </div>
      )}

      {/* Analysis */}
      {analysis && !loading && (
        <div className="space-y-3">
          {/* Glyph breakdown */}
          {analysis.glyphs?.length > 0 && (
            <div>
              <span className="text-egypt-gold text-xs uppercase tracking-wider block mb-1.5">
                Components
              </span>
              <div className="space-y-1">
                {analysis.glyphs.map((g, i) => (
                  <div key={i} className="flex items-center gap-2 text-sm">
                    <span className="font-hieroglyph text-xl w-8 text-center">{g.unicode}</span>
                    <span className="text-egypt-sand/60 font-mono text-xs w-10">
                      {g.gardiner}
                    </span>
                    {g.transliteration && (
                      <span className="text-egypt-gold-bright font-mono text-xs">
                        {g.transliteration}
                      </span>
                    )}
                    <span className="text-egypt-papyrus/60 text-xs">
                      {g.meaning || g.description}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Known meanings */}
          {analysis.known_meanings?.length > 0 && (
            <div>
              <span className="text-egypt-gold text-xs uppercase tracking-wider block mb-1">
                Known Meanings
              </span>
              <div className="flex flex-wrap gap-1.5">
                {analysis.known_meanings.map((m, i) => (
                  <span
                    key={i}
                    className="px-2 py-0.5 text-xs rounded bg-egypt-gold/10 text-egypt-gold border border-egypt-gold-dim/30"
                  >
                    {m}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Speakable text */}
          {analysis.speakable && (
            <div>
              <span className="text-egypt-gold text-xs uppercase tracking-wider block mb-1">
                Pronunciation
              </span>
              <p className="text-egypt-papyrus font-mono text-sm italic">
                /{analysis.speakable}/
              </p>
            </div>
          )}

          {/* AI meaning */}
          {analysis.ai_meaning?.available && analysis.ai_meaning.meaning && (
            <div>
              <span className="text-egypt-turquoise text-xs uppercase tracking-wider block mb-1">
                AI Analysis
              </span>
              <p className="text-egypt-papyrus/80 text-sm leading-relaxed">
                {analysis.ai_meaning.meaning}
              </p>
            </div>
          )}

          {/* Semitic Vocalization */}
          {analysis.vocalization?.has_cognates && (
            <div className="mt-3 pt-3 border-t border-egypt-gold-dim/20">
              <span className="text-purple-400 text-xs uppercase tracking-wider block mb-2">
                Afro-Asiatic Reconstruction
              </span>
              <div className="p-2.5 rounded-lg bg-purple-500/10 border border-purple-500/20">
                <p className="text-purple-200 text-sm font-mono mb-2">
                  /{analysis.vocalization.fluid_pronunciation}/
                </p>
                {analysis.vocalization.vocalized_words?.filter(w => w.has_cognate).map((w, i) => (
                  <div key={i} className="mb-2 last:mb-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-purple-300 font-mono text-xs font-bold">{w.root}</span>
                      <span className="text-purple-200/60 text-[10px]">→</span>
                      <span className="text-purple-200 font-mono text-xs">{w.reconstructed}</span>
                      <span className="text-purple-400/50 text-[10px]">({w.confidence})</span>
                    </div>
                    {w.arabic_cognate && (
                      <p className="text-purple-200/50 text-[10px] mt-0.5">
                        Arabic: {w.arabic_cognate} — {w.arabic_meaning}
                      </p>
                    )}
                    {w.coptic && (
                      <p className="text-purple-200/50 text-[10px]">
                        Coptic: {w.coptic}
                      </p>
                    )}
                    {w.notes && (
                      <p className="text-purple-200/40 text-[10px] mt-0.5 leading-tight">
                        {w.notes}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Lost Word Analysis */}
          {analysis.lost_word_analysis && (
            <div className="mt-3 pt-3 border-t border-egypt-gold-dim/20">
              {analysis.lost_word_analysis.status === 'known' ? (
                <div>
                  <span className="text-green-400 text-xs uppercase tracking-wider block mb-1">
                    Known Word
                  </span>
                  <p className="text-green-300/80 text-sm">
                    Found in the TLA corpus — appears {analysis.lost_word_analysis.frequency}x in ancient texts
                  </p>
                </div>
              ) : analysis.lost_word_analysis.is_lost_word ? (
                <div className="p-2.5 rounded-lg bg-amber-500/10 border border-amber-500/30">
                  <div className="flex items-center gap-2 mb-1.5">
                    <span className="text-amber-400 text-sm font-bold">
                      Possible Lost Word Discovered
                    </span>
                    <span className="text-amber-300 text-xs px-1.5 py-0.5 rounded bg-amber-500/20">
                      {analysis.lost_word_analysis.score}% match
                    </span>
                  </div>
                  <p className="text-amber-200/70 text-xs mb-1.5">
                    Root: <span className="font-mono font-bold">{analysis.lost_word_analysis.root}</span> —
                    not found in {analysis.lost_word_analysis.total_known_words} known Egyptian words
                  </p>
                  {analysis.lost_word_analysis.analysis?.map((reason, i) => (
                    <p key={i} className="text-amber-200/50 text-[10px] leading-tight">
                      — {reason}
                    </p>
                  ))}
                  {analysis.near_matches?.length > 0 && (
                    <div className="mt-2">
                      <span className="text-amber-300/60 text-[10px] uppercase">Similar known words:</span>
                      {analysis.near_matches.map((m, i) => (
                        <span key={i} className="text-amber-200/50 text-[10px] ml-1 font-mono">
                          {m.root}({m.frequency}x)
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ) : analysis.lost_word_analysis.root ? (
                <div>
                  <span className="text-egypt-sand/40 text-xs uppercase tracking-wider block mb-1">
                    Word Analysis
                  </span>
                  <p className="text-egypt-sand/30 text-xs">
                    Root "{analysis.lost_word_analysis.root}" — unlikely to be a real Egyptian word ({analysis.lost_word_analysis.score}% match)
                  </p>
                </div>
              ) : null}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
