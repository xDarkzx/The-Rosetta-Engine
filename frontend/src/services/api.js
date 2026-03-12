const API_BASE = '/api'

export async function fetchGlyphs({ category, type, search } = {}) {
  const params = new URLSearchParams()
  if (category) params.set('category', category)
  if (type) params.set('type', type)
  if (search) params.set('search', search)

  const url = `${API_BASE}/glyphs${params.toString() ? '?' + params : ''}`
  const res = await fetch(url)
  return res.json()
}

export async function fetchCategories() {
  const res = await fetch(`${API_BASE}/glyphs/categories/list`)
  return res.json()
}

export async function translateText(text) {
  const res = await fetch(`${API_BASE}/translate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  })
  return res.json()
}

export async function analyzeGlyphs(glyphIds, transliteration) {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ glyphs: glyphIds, transliteration }),
  })
  return res.json()
}

export async function speakGlyphs(transliteration, glyphIds = []) {
  const res = await fetch(`${API_BASE}/speak`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ transliteration, glyphs: glyphIds }),
  })
  return res.json()
}

export async function checkSpeakStatus() {
  const res = await fetch(`${API_BASE}/speak/status`)
  return res.json()
}

export async function fetchWords(category) {
  const params = new URLSearchParams()
  if (category) params.set('category', category)
  const url = `${API_BASE}/words${params.toString() ? '?' + params : ''}`
  const res = await fetch(url)
  return res.json()
}

export async function fetchRandomWord(category, count = 1) {
  const params = new URLSearchParams()
  if (category) params.set('category', category)
  params.set('count', count)
  const res = await fetch(`${API_BASE}/words/random?${params}`)
  return res.json()
}

export async function fetchWordCategories() {
  const res = await fetch(`${API_BASE}/words/categories`)
  return res.json()
}

export async function fetchRandomSentence() {
  const res = await fetch(`${API_BASE}/words/sentence`)
  return res.json()
}

export async function analyzeLostWord(glyphIds) {
  const res = await fetch(`${API_BASE}/lost-words/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ glyph_ids: glyphIds }),
  })
  return res.json()
}

export async function fetchLostWordStats() {
  const res = await fetch(`${API_BASE}/lost-words/stats`)
  return res.json()
}
