import { storageGet, storageRemove, storageSet } from '../utils/storage.js'

const DB_KEY = 'fakelens.demo.data'
const MOCK_USER_KEY = 'fakelens.demo.user'
const delay = (ms) => new Promise((r) => setTimeout(r, ms))
const uid = () => Math.random().toString(36).slice(2, 10)
const emptyDb = () => ({ conversations: [], messages: {}, results: {} })

function saveMockUser(user) {
  storageSet(MOCK_USER_KEY, JSON.stringify(user))
  return user
}

function load() {
  const saved = storageGet(DB_KEY)
  if (saved === null) return emptyDb()

  let db
  try {
    db = JSON.parse(saved)
  } catch {
    throw new Error(
      'Saved demo data is unreadable and has not been overwritten. Clear local demo data in Settings to reset it.'
    )
  }

  if (
    !db || !Array.isArray(db.conversations) ||
    !db.messages || typeof db.messages !== 'object' || Array.isArray(db.messages) ||
    !db.results || typeof db.results !== 'object' || Array.isArray(db.results)
  ) {
    throw new Error(
      'Saved demo data has an invalid format and has not been overwritten. Clear local demo data in Settings to reset it.'
    )
  }
  return db
}
function save(db) {
  storageSet(DB_KEY, JSON.stringify(db))
}

export const BANGLA_RE = /[ঀ-৿]/
const LATIN_RE = /\p{Script=Latin}/u

export function detectLanguage(text = '') {
  const letters = text.match(/[\p{L}]/gu) || []
  const bangla = letters.filter((letter) => BANGLA_RE.test(letter)).length
  const latin = letters.filter((letter) => LATIN_RE.test(letter)).length
  if (!letters.length) return 'Unknown'
  const banglaRatio = bangla / letters.length
  const latinRatio = latin / letters.length
  if (banglaRatio >= 0.6) return 'Bangla'
  if (banglaRatio <= 0.1 && latinRatio >= 0.6) return 'English'
  if (bangla && latin) return 'Mixed'
  if (latinRatio >= 0.6) return 'English'
  return 'Unknown'
}

export const mockAuth = {
  async login({ username }) {
    await delay(320)
    const user = saveMockUser({ id: 1, username, email: `${username}@demo.local`, first_name: '', last_name: '', date_joined: new Date().toISOString() })
    return { token: `demo.${uid()}`, user }
  },
  async register({ username, email }) {
    await delay(380)
    const user = saveMockUser({ id: 1, username, email, first_name: '', last_name: '', date_joined: new Date().toISOString() })
    return { token: `demo.${uid()}`, user }
  },
  async profile() {
    await delay(120)
    try {
      const user = JSON.parse(storageGet(MOCK_USER_KEY) || 'null')
      if (user && typeof user.username === 'string') return user
    } catch {
    }
    return { id: 1, username: 'demo', email: 'demo@demo.local', first_name: '', last_name: '', date_joined: new Date().toISOString() }
  },
  async logout() {
    await delay(80)
    storageRemove(MOCK_USER_KEY)
  },
}

export const mockChat = {
  async listConversations() {
    await delay(180)
    const db = load()
    return [...db.conversations].sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
  },
  async createConversation(title = 'New analysis') {
    await delay(140)
    const db = load()
    const now = new Date().toISOString()
    const conv = { id: uid(), title, created_at: now, updated_at: now, message_count: 0 }
    db.conversations.unshift(conv)
    db.messages[conv.id] = []
    save(db)
    return conv
  },
  async getMessages(id) {
    await delay(150)
    return load().messages[id] || []
  },
  async renameConversation(id, title) {
    await delay(120)
    const db = load()
    const c = db.conversations.find((x) => x.id === id)
    if (!c) throw new Error('Conversation not found')
    c.title = title
    c.updated_at = new Date().toISOString()
    save(db)
    return c
  },
  async deleteConversation(id) {
    await delay(140)
    const db = load()
    db.conversations = db.conversations.filter((c) => c.id !== id)
    delete db.messages[id]
    save(db)
  },
  async appendMessage(conversationId, message) {
    const db = load()
    db.messages[conversationId] = db.messages[conversationId] || []
    const row = { id: uid(), created_at: new Date().toISOString(), ...message }
    db.messages[conversationId].push(row)
    const c = db.conversations.find((x) => x.id === conversationId)
    if (c) {
      c.updated_at = row.created_at
      c.message_count = db.messages[conversationId].length
      if (c.title === 'New analysis' && message.role === 'user') {
        c.title = message.content.trim().split('\n')[0].slice(0, 56) || 'New analysis'
      }
    }
    save(db)
    return row
  },
}

export const mockDetection = {
  async analyze({ text }) {
    await delay(900)
    const language = detectLanguage(text)
    const words = text.split(/\s+/).filter(Boolean).slice(0, 10)
    const db = load()
    const result = {
      id: uid(),
      demo: true,
      demo_notice:
        'DEMO MODE: no trained model is connected, so FakeLENS.ai has not analysed this text. ' +
        'The numbers below are layout placeholders, not a prediction. Set VITE_USE_MOCK=false and start the Django backend for real results.',
      original_text: text,
      predicted_label: null,
      fake_probability: 0.5,
      real_probability: 0.5,
      confidence: 0.5,
      model_name: null,
      detected_language: language,
      processing_time: 0,
      created_at: new Date().toISOString(),
      explanation: {
        lime: words.map((w) => [w, 0]),
        shap: words.map((w) => [w, 0]),
        generated_explanation: null,
        explanation_source: null,
      },
    }
    db.results[result.id] = result
    save(db)
    return result
  },
  async history({ label, q } = {}) {
    await delay(160)
    const query = String(q || '').trim().toLowerCase()
    return Object.values(load().results)
      .filter((result) => (!label || result.predicted_label === label) &&
        (!query || String(result.original_text || '').toLowerCase().includes(query)))
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  },
  async getResult(id) {
    await delay(120)
    const r = load().results[id]
    if (!r) throw new Error('Result not found')
    return r
  },
  async analytics() {
    await delay(160)
    const results = Object.values(load().results)
    return {
      demo: true,
      total_analyses: results.length,
      fake_count: 0,
      real_count: 0,
      unscored_count: results.length,
      average_confidence: null,
      by_language: {},
      by_model: {},
      recent: results.slice(0, 7).map((r) => ({ date: r.created_at.slice(0, 10), count: 1 })),
    }
  },
}
