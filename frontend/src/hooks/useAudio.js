import { useState, useRef, useCallback } from 'react'

export function useAudio() {
  const [isPlaying, setIsPlaying] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [audioUrl, setAudioUrl] = useState(null)
  const [error, setError] = useState(null)
  const audioRef = useRef(null)

  const play = useCallback((url) => {
    setError(null)

    if (audioRef.current) {
      audioRef.current.pause()
      audioRef.current = null
    }

    const audio = new Audio(url)
    audioRef.current = audio
    setAudioUrl(url)

    audio.addEventListener('playing', () => setIsPlaying(true))
    audio.addEventListener('ended', () => setIsPlaying(false))
    audio.addEventListener('pause', () => setIsPlaying(false))
    audio.addEventListener('error', () => {
      setIsPlaying(false)
      setError('Failed to play audio')
    })

    audio.play().catch((err) => {
      setError(err.message)
      setIsPlaying(false)
    })
  }, [])

  const stop = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause()
      audioRef.current.currentTime = 0
    }
    setIsPlaying(false)
  }, [])

  return {
    isPlaying,
    isLoading,
    setIsLoading,
    audioUrl,
    error,
    play,
    stop,
  }
}
