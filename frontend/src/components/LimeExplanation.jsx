import { Highlighter } from 'lucide-react'
import ExplanationShell, { EmptyExplanation, Legend, WeightRow, splitWeights } from './ExplanationShell.jsx'

<<<<<<< HEAD
function HighlightedText({ text = '', weights = [], max = 0 }) {
  if (!text) return null
  const lookup = new Map(weights.map(([w, v]) => [w.toLowerCase(), v]))
=======

function HighlightedText({ text = '', weights = [], max = 0 }) {
  if (!text) return null
  const lookup = new Map(weights.map(([w, v]) => [w.toLowerCase(), v]))
  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  const parts = text.split(/([^\wঀ-৿‌‍]+)/u)

  return (
    <p className="max-h-52 overflow-y-auto rounded-lg border bg-white p-3 text-[13px] leading-7 fl-divider fl-scroll dark:bg-navy-950/60">
      {parts.map((part, i) => {
        const v = lookup.get(part.toLowerCase())
        if (v === undefined || !part.trim() || max === 0) return <span key={i} className="bn">{part}</span>
        const alpha = Math.min(0.42, (Math.abs(v) / max) * 0.42)
        return (
          <span
            key={i}
            className="rounded px-0.5 bn"
            title={`${part}: ${v > 0 ? '+' : ''}${v.toFixed(3)}`}
            style={{ backgroundColor: v > 0 ? `rgb(34 197 94 / ${alpha})` : `rgb(239 68 68 / ${alpha})` }}
          >
            {part}
          </span>
        )
      })}
    </p>
  )
}

export default function LimeExplanation({ lime = [], text = '', defaultOpen = false }) {
  const { sorted, max, towardReal, towardFake } = splitWeights(lime)

  return (
    <ExplanationShell
      icon={Highlighter}
      title="LIME — which words drove the prediction"
      badge={sorted.length ? `${sorted.length} features` : 'unavailable'}
      caption="LIME perturbs the article and measures how the model's P(Real) changes. Weights describe the model's behaviour on this text — they are not evidence that a claim is true or false."
      defaultOpen={defaultOpen}
    >
      {!sorted.length ? (
        <EmptyExplanation what="LIME" />
      ) : (
        <>
          <Legend />
          <ul className="space-y-1.5">
            {sorted.slice(0, 12).map(([w, v]) => <WeightRow key={w + v} word={w} value={v} max={max} />)}
          </ul>
          <div className="grid gap-3 pt-1 sm:grid-cols-2">
            <div>
              <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-green-600 dark:text-green-400">Toward Real</p>
              <p className="text-xs leading-relaxed bn fl-muted">{towardReal.slice(0, 6).map(([w]) => w).join(', ') || '—'}</p>
            </div>
            <div>
              <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-red-600 dark:text-red-400">Toward Fake</p>
              <p className="text-xs leading-relaxed bn fl-muted">{towardFake.slice(0, 6).map(([w]) => w).join(', ') || '—'}</p>
            </div>
          </div>
          {text && (
            <div className="pt-1">
              <p className="mb-1.5 text-[11px] font-semibold uppercase tracking-wide fl-muted">Article with weights applied</p>
              <HighlightedText text={text} weights={sorted} max={max} />
            </div>
          )}
        </>
      )}
    </ExplanationShell>
  )
}
