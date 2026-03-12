import React, { useState, useCallback } from 'react'
import SymbolGrid from './components/SymbolGrid'
import CartoucheBoard from './components/CartoucheBoard'
import TextInput from './components/TextInput'
import MeaningPanel from './components/MeaningPanel'
import SpeakButton from './components/SpeakButton'
import AudioPlayer from './components/AudioPlayer'
import WordGenerator from './components/WordGenerator'
import { useDragDrop } from './hooks/useDragDrop'
import { useAudio } from './hooks/useAudio'

export default function App() {
  const {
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
  } = useDragDrop()

  const audio = useAudio()
  const [translationResult, setTranslationResult] = useState(null)

  const handleGlyphClick = useCallback(
    (glyph) => {
      addGlyph(glyph)
    },
    [addGlyph]
  )

  const handleTranslation = useCallback(
    (result) => {
      setTranslationResult(result)
      if (result.glyphs?.length > 0) {
        setBoardGlyphs(
          result.glyphs.map((g) => ({ ...g, instanceId: Date.now() + Math.random() }))
        )
      }
    },
    [setBoardGlyphs]
  )

  const handleLoadWord = useCallback(
    (word) => {
      if (word.glyphs?.length > 0) {
        setBoardGlyphs(
          word.glyphs.map((g) => ({ ...g, instanceId: Date.now() + Math.random() }))
        )
        setTranslationResult({
          input: word.english,
          transliteration: word.transliteration,
          glyphs: word.glyphs,
          unmatched_words: [],
          ai_translation: null,
          notes: word.notes,
          pronunciation: word.pronunciation,
        })
      }
    },
    [setBoardGlyphs]
  )

  return (
    <div className="min-h-screen bg-egypt-blue-dark text-egypt-papyrus overflow-x-hidden">
      {/* Subtle background pattern */}
      <div className="fixed inset-0 opacity-[0.03] pointer-events-none"
           style={{
             backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23d4a843' fill-opacity='1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
           }}
      />

      {/* Header */}
      <header className="relative border-b border-egypt-gold-dim/20 bg-egypt-blue/40 backdrop-blur-sm">
        <div className="max-w-[1400px] mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="font-hieroglyph text-4xl text-egypt-gold animate-glow-pulse">
              &#x2625;
            </span>
            <div>
              <h1 className="font-display text-2xl font-bold tracking-wide">
                <span className="text-egypt-gold">The Rosetta</span>{' '}
                <span className="text-egypt-papyrus">Engine</span>
              </h1>
              <p className="text-egypt-sand/40 text-xs tracking-widest uppercase">
                Ancient Egyptian Hieroglyph Explorer
              </p>
            </div>
          </div>
          <div className="hidden lg:flex items-center gap-4 text-egypt-sand/40 text-xs">
            <span>Drag glyphs to board</span>
            <span className="text-egypt-gold-dim">|</span>
            <span>Type English to translate</span>
            <span className="text-egypt-gold-dim">|</span>
            <span>Hit Speak to hear it</span>
          </div>
        </div>
      </header>

      {/* Main layout */}
      <main className="max-w-[1400px] mx-auto px-4 sm:px-6 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 lg:gap-5">
          {/* Left: Symbol Library */}
          <div className="lg:col-span-3 lg:max-h-[calc(100vh-120px)] lg:sticky lg:top-4 min-w-0">
            <SymbolGrid
              onDragStart={handleDragStart}
              onGlyphClick={handleGlyphClick}
            />
          </div>

          {/* Center: Board + Word Generator + Input + Speak */}
          <div className="lg:col-span-6 space-y-4 min-w-0">
            <CartoucheBoard
              glyphs={boardGlyphs}
              onRemove={removeGlyph}
              onReorder={reorderGlyphs}
              onClear={clearBoard}
              dragOverBoard={dragOverBoard}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            />

            <WordGenerator onLoadWord={handleLoadWord} />

            <TextInput onTranslation={handleTranslation} />

            <SpeakButton boardGlyphs={boardGlyphs} audio={audio} />

            <AudioPlayer audioUrl={audio.audioUrl} isPlaying={audio.isPlaying} />
          </div>

          {/* Right: Meaning Panel */}
          <div className="lg:col-span-3 min-w-0">
            <MeaningPanel
              boardGlyphs={boardGlyphs}
              translationResult={translationResult}
            />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-egypt-gold-dim/10 mt-12 py-4">
        <p className="text-center text-egypt-sand/20 text-xs font-display">
          The Rosetta Engine — Built with AI
        </p>
      </footer>
    </div>
  )
}
