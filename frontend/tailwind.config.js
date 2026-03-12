/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        egypt: {
          gold: '#d4a843',
          'gold-bright': '#f0c75e',
          'gold-dim': '#a07830',
          blue: '#1a2744',
          'blue-deep': '#0d1a2f',
          'blue-dark': '#070e1a',
          sand: '#c4a265',
          papyrus: '#e8d5a3',
          red: '#c0392b',
          turquoise: '#1abc9c',
        },
      },
      fontFamily: {
        hieroglyph: ['Noto Sans Egyptian Hieroglyphs', 'Segoe UI Historic', 'serif'],
        display: ['Cinzel', 'Georgia', 'serif'],
      },
      boxShadow: {
        glow: '0 0 15px rgba(212, 168, 67, 0.4)',
        'glow-strong': '0 0 30px rgba(212, 168, 67, 0.6)',
      },
      animation: {
        'glow-pulse': 'glow-pulse 2s ease-in-out infinite',
        'float': 'float 3s ease-in-out infinite',
        'shimmer': 'shimmer 2s linear infinite',
      },
      keyframes: {
        'glow-pulse': {
          '0%, 100%': { boxShadow: '0 0 5px rgba(212, 168, 67, 0.3)' },
          '50%': { boxShadow: '0 0 20px rgba(212, 168, 67, 0.6)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-5px)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
    },
  },
  plugins: [],
}
