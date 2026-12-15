export const pct = (v, digits = 1) =>
  v === null || v === undefined || Number.isNaN(v) ? '—' : `${(v * 100).toFixed(digits)}%`

export const seconds = (v) =>
  v === null || v === undefined ? '—' : v < 1 ? `${Math.round(v * 1000)} ms` : `${v.toFixed(2)} s`

export function timeAgo(iso) {
  if (!iso) return ''
  const diff = (Date.now() - new Date(iso).getTime()) / 1000
  if (diff < 60) return 'just now'
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`
  return new Date(iso).toLocaleDateString()
}

export const clockTime = (iso) =>
  iso ? new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''

export const fullDate = (iso) =>
  iso ? new Date(iso).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }) : '—'

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export function groupByRecency(items, key = 'updated_at') {
  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const weekAgo = startOfToday - 6 * 86400000
  const groups = { Today: [], 'Previous 7 days': [], Older: [] }
  for (const item of items) {
    const t = new Date(item[key]).getTime()
    if (t >= startOfToday) groups.Today.push(item)
    else if (t >= weekAgo) groups['Previous 7 days'].push(item)
    else groups.Older.push(item)
  }
  return Object.entries(groups).filter(([, v]) => v.length)
}

export const MODEL_LABELS = {
  mbert: 'mBERT',
  xlmr_base: 'XLM-RoBERTa base',
  distilbert: 'DistilBERT multilingual',
  banglabert: 'BanglaBERT',
}
export const modelLabel = (key) => MODEL_LABELS[key] || key || '—'

export const hasBangla = (text = '') => /[ঀ-৿]/.test(text)
