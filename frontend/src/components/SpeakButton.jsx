import React, { useState, useRef, useCallback, useEffect } from 'react'
import { speakGlyphs } from '../services/api'

export default function SpeakButton({ boardGlyphs, audio }) {
  const [loading, setLoading] = useState(false)
  const [particles, setParticles] = useState([])
  const buttonRef = useRef(null)

  const transliteration = boardGlyphs
    .filter((g) => g.transliteration)
    .map((g) => g.transliteration)
    .join('-')

  const glyphIds = boardGlyphs.map((g) => g.id)

  const spawnParticles = useCallback(() => {
    const rect = buttonRef.current?.getBoundingClientRect()
    if (!rect) return

    const newParticles = Array.from({ length: 12 }, (_, i) => ({
      id: Date.now() + i,
      x: rect.width / 2 + (Math.random() - 0.5) * rect.width,
      y: 0,
      delay: Math.random() * 0.3,
    }))
    setParticles(newParticles)
    setTimeout(() => setParticles([]), 2000)
  }, [])

  const handleSpeak = async () => {
    if (!transliteration || loading) return
    setLoading(true)
    audio.setIsLoading(true)

    try {
      const result = await speakGlyphs(transliteration, glyphIds)
      if (result.audio_url) {
        audio.play(result.audio_url)
        spawnParticles()
      }
    } catch (err) {
      console.error('Speak failed:', err)
    } finally {
      setLoading(false)
      audio.setIsLoading(false)
    }
  }

  const disabled = !transliteration || loading

  return (
    <div className="relative">
      <button
        ref={buttonRef}
        onClick={handleSpeak}
        disabled={disabled}
        className="btn-egyptian w-full text-base flex items-center justify-center gap-2 py-3 relative overflow-hidden"
      >
        {loading ? (
          <>
            <span className="w-5 h-5 border-2 border-egypt-blue-dark/30 border-t-egypt-blue-dark rounded-full animate-spin" />
            Generating Voice...
          </>
        ) : audio.isPlaying ? (
          <>
            <SoundWaveIcon />
            Speaking...
          </>
        ) : (
          <>
            <SpeakerIcon />
            Speak
          </>
        )}

        {/* Particles */}
        {particles.map((p) => (
          <span
            key={p.id}
            className="particle"
            style={{
              left: p.x,
              top: p.y,
              animationDelay: `${p.delay}s`,
            }}
          />
        ))}
      </button>

      {audio.error && (
        <p className="text-red-400 text-xs mt-1 text-center">{audio.error}</p>
      )}
    </div>
  )
}

function SpeakerIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
      <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
      <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
    </svg>
  )
}

function SoundWaveIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <line x1="4" y1="8" x2="4" y2="16" className="animate-pulse" />
      <line x1="8" y1="5" x2="8" y2="19" className="animate-pulse" style={{ animationDelay: '0.1s' }} />
      <line x1="12" y1="3" x2="12" y2="21" className="animate-pulse" style={{ animationDelay: '0.2s' }} />
      <line x1="16" y1="5" x2="16" y2="19" className="animate-pulse" style={{ animationDelay: '0.3s' }} />
      <line x1="20" y1="8" x2="20" y2="16" className="animate-pulse" style={{ animationDelay: '0.4s' }} />
    </svg>
  )
}
