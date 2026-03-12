import React, { useRef, useEffect, useState } from 'react'

export default function AudioPlayer({ audioUrl, isPlaying }) {
  const canvasRef = useRef(null)
  const animFrameRef = useRef(null)
  const [bars] = useState(() => Array.from({ length: 32 }, () => Math.random()))

  useEffect(() => {
    if (!canvasRef.current || !audioUrl) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    const width = canvas.width
    const height = canvas.height

    const draw = () => {
      ctx.clearRect(0, 0, width, height)

      const barWidth = (width / bars.length) - 2
      const time = Date.now() / 1000

      bars.forEach((base, i) => {
        const amplitude = isPlaying
          ? 0.3 + 0.7 * Math.abs(Math.sin(time * 3 + i * 0.5) * Math.cos(time * 2 + i * 0.3))
          : 0.05 + base * 0.1

        const barHeight = amplitude * height * 0.8
        const x = i * (barWidth + 2)
        const y = (height - barHeight) / 2

        const gradient = ctx.createLinearGradient(x, y, x, y + barHeight)
        gradient.addColorStop(0, isPlaying ? '#f0c75e' : '#a07830')
        gradient.addColorStop(0.5, isPlaying ? '#d4a843' : '#7a5a24')
        gradient.addColorStop(1, isPlaying ? '#f0c75e' : '#a07830')

        ctx.fillStyle = gradient
        ctx.fillRect(x, y, barWidth, barHeight)
      })

      animFrameRef.current = requestAnimationFrame(draw)
    }

    draw()
    return () => {
      if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current)
    }
  }, [audioUrl, isPlaying, bars])

  if (!audioUrl) return null

  return (
    <div className="panel mt-2">
      <canvas
        ref={canvasRef}
        width={400}
        height={60}
        className="w-full h-[60px] rounded"
      />
    </div>
  )
}
