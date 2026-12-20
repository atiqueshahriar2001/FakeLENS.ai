import { useEffect, useRef, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { Clock, Search, ShieldCheck, ShieldQuestion, ShieldX, X } from 'lucide-react'
import ChatHeader from '../components/ChatHeader.jsx'
import DetectionResultCard from '../components/DetectionResultCard.jsx'
import LimeExplanation from '../components/LimeExplanation.jsx'
import ShapExplanation from '../components/ShapExplanation.jsx'
import { SkeletonCard } from '../components/Skeleton.jsx'
import * as detectionService from '../services/detectionService.js'
import { useToast } from '../context/ToastContext.jsx'
import { modelLabel, pct, timeAgo } from '../utils/format.js'

const FILTERS = [
  { key: 'all', label: 'All' },
  { key: 'Fake', label: 'Likely Fake' },
  { key: 'Real', label: 'Likely Real' },
]

function Verdict({ label }) {
  if (label === 'Fake') return <span className="fl-chip bg-red-50 text-red-700 dark:bg-red-500/10 dark:text-red-300"><ShieldX size={11} /> Likely Fake</span>
  if (label === 'Real') return <span className="fl-chip bg-green-50 text-green-700 dark:bg-green-500/10 dark:text-green-300"><ShieldCheck size={11} /> Likely Real</span>
  return <span className="fl-chip bg-amber-50 text-amber-800 dark:bg-amber-500/10 dark:text-amber-200"><ShieldQuestion size={11} /> No prediction</span>
}

export default function HistoryPage() {
  const { openSidebar } = useOutletContext()
  const toast = useToast()
  const [rows, setRows] = useState([])
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState('all')
  const [open, setOpen] = useState(null)
  const isDetailOpen = Boolean(open)
  const detailRef = useRef(null)
  const closeDetailRef = useRef(null)
  const previouslyFocusedRef = useRef(null)

  const openResult = async (result) => {
    previouslyFocusedRef.current = document.activeElement
    setOpen(result)
    try {
      const detail = await detectionService.getResult(result.id)
      setOpen((current) => current?.id === result.id ? detail : current)
    } catch (e) {
      toast.error(e.message)
    }
  }

  useEffect(() => {
    if (!isDetailOpen) return
    closeDetailRef.current?.focus()

    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        event.preventDefault()
        setOpen(null)
        return
      }
      if (event.key !== 'Tab') return

      const focusable = detailRef.current?.querySelectorAll(
        'button:not(:disabled), [href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex="-1"])'
      )
      if (!focusable?.length) {
        event.preventDefault()
        detailRef.current?.focus()
        return
      }
      const first = focusable[0]
      const last = focusable[focusable.length - 1]
      if (event.shiftKey && (document.activeElement === first || !detailRef.current.contains(document.activeElement))) {
        event.preventDefault()
        last.focus()
      } else if (!event.shiftKey && (document.activeElement === last || !detailRef.current.contains(document.activeElement))) {
        event.preventDefault()
        first.focus()
      }
    }

    window.addEventListener('keydown', onKeyDown)
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      previouslyFocusedRef.current?.focus?.()
    }
  }, [isDetailOpen])

  useEffect(() => {
    let alive = true
    const timer = setTimeout(async () => {
      setLoading(true)
      try {
        const data = await detectionService.history({
          label: filter === 'all' ? undefined : filter,
          q: query.trim(),
        })
        if (alive) setRows(Array.isArray(data) ? data : [])
      } catch (e) {
        if (alive) {
          setRows([])
          toast.error(e.message)
        }
      } finally {
        if (alive) setLoading(false)
      }
    }, query.trim() ? 250 : 0)
    return () => {
      alive = false
      clearTimeout(timer)
    }
  }, [filter, query, toast])

  return (
    <>
      <ChatHeader title="Detection history" subtitle={`${rows.length} saved analys${rows.length === 1 ? 'is' : 'es'}`} onOpenSidebar={openSidebar} />

      <div className="fl-scroll flex-1 overflow-y-auto">
        <div className="mx-auto w-full max-w-3xl space-y-4 px-4 py-6 sm:px-6">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
            <div className="relative flex-1">
              <Search size={15} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-navy-400" />
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search analysed text" aria-label="Search analyses" className="fl-input pl-9" />
            </div>
            <div className="flex gap-1 rounded-xl border p-1 fl-divider">
              {FILTERS.map((f) => (
                <button
                  key={f.key}
                  onClick={() => setFilter(f.key)}
                  aria-pressed={filter === f.key}
                  className={`rounded-lg px-3 py-1.5 text-[12px] font-medium transition ${filter === f.key ? 'bg-electric-600 text-white' : 'fl-muted hover:bg-navy-50 dark:hover:bg-white/5'}`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </div>

          {loading ? (
            <div className="space-y-3">{Array.from({ length: 3 }).map((_, i) => <SkeletonCard key={i} />)}</div>
          ) : !rows.length ? (
            <div className="fl-card grid place-items-center gap-2 px-6 py-16 text-center">
              <Clock size={22} className="text-navy-300" />
              <p className="text-[14px] font-medium">
                {query.trim() || filter !== 'all' ? 'Nothing matches those filters.' : 'No analyses yet'}
              </p>
              <p className="max-w-xs text-[12.5px] fl-muted">
                {query.trim() || filter !== 'all'
                  ? 'Try changing your search or filter.'
                  : 'Every article you submit in a chat is saved here with its prediction and evidence.'}
              </p>
            </div>
          ) : (
            <ul className="space-y-2.5">
              {rows.map((r) => (
                <li key={r.id} className="fl-card overflow-hidden">
                  <button onClick={() => openResult(r)} className="w-full p-4 text-left transition hover:bg-navy-50/60 dark:hover:bg-white/[.03]">
                    <div className="mb-2 flex flex-wrap items-center gap-2">
                      <Verdict label={r.predicted_label} />
                      {r.predicted_label && <span className="font-mono text-[11px] tabular-nums fl-muted">{pct(r.confidence, 0)} confidence</span>}
                      <span className="ml-auto text-[11px] fl-muted">{timeAgo(r.created_at)}</span>
                    </div>
                    <p className="line-clamp-2 text-[13px] leading-relaxed bn">{r.original_text}</p>
                    <p className="mt-2 text-[11px] fl-muted">
                      {r.detected_language || '—'} · {r.model_name ? modelLabel(r.model_name) : 'no model'}
                    </p>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {open && (
        <div className="fixed inset-0 z-50 flex justify-end">
          <div className="absolute inset-0 animate-fade-in bg-navy-950/50 backdrop-blur-sm" onClick={() => setOpen(null)} />
          <div
            ref={detailRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="history-detail-title"
            tabIndex={-1}
            className="fl-scroll relative flex h-full w-full max-w-lg flex-col overflow-y-auto border-l bg-white fl-divider dark:bg-navy-950"
          >
            <div className="sticky top-0 z-10 flex items-center justify-between border-b bg-white/90 px-5 py-3 backdrop-blur fl-divider dark:bg-navy-950/90">
              <h2 id="history-detail-title" className="text-[14px] font-semibold">Analysis detail</h2>
              <button ref={closeDetailRef} onClick={() => setOpen(null)} aria-label="Close" className="fl-btn-ghost h-8 w-8 !px-0"><X size={16} /></button>
            </div>
            <div className="space-y-4 p-5">
              <DetectionResultCard result={open} />
              <div>
                <p className="fl-label">Submitted text</p>
                <p className="fl-scroll max-h-56 overflow-y-auto rounded-xl border p-3 text-[13px] leading-relaxed fl-divider bn">{open.original_text}</p>
              </div>
              {open.explanation?.generated_explanation && (
                <div>
                  <p className="fl-label">Generated explanation</p>
                  <p className="rounded-xl border p-3 text-[13px] leading-relaxed fl-divider bn">{open.explanation.generated_explanation}</p>
                </div>
              )}
              {(open.explanation?.lime?.length || open.explanation?.shap?.length) ? (
                <div className="space-y-2">
                  <LimeExplanation lime={open.explanation.lime} text={open.original_text} defaultOpen />
                  <ShapExplanation shap={open.explanation.shap} />
                </div>
              ) : null}
            </div>
          </div>
        </div>
      )}
    </>
  )
}
