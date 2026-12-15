import { ChevronDown } from 'lucide-react'
import { useState } from 'react'

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default function ExplanationShell({ icon: Icon, title, caption, badge, defaultOpen = false, children }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="overflow-hidden rounded-xl border fl-divider bg-navy-50/50 dark:bg-white/[.03]">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        className="flex w-full items-center gap-2.5 px-4 py-3 text-left transition hover:bg-navy-100/60 dark:hover:bg-white/5"
      >
        {Icon && <Icon size={15} className="shrink-0 text-electric-600 dark:text-electric-400" />}
        <span className="flex-1 text-[13px] font-semibold">{title}</span>
        {badge && <span className="fl-chip bg-navy-100 text-navy-600 dark:bg-white/10 dark:text-navy-300">{badge}</span>}
        <ChevronDown size={16} className={`shrink-0 fl-muted transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      {open && (
        <div className="animate-fade-in space-y-3 border-t px-4 py-4 fl-divider">
          {caption && <p className="text-[11px] leading-relaxed fl-muted">{caption}</p>}
          {children}
        </div>
      )}
    </div>
  )
}

export function WeightRow({ word, value, max }) {
<<<<<<< HEAD
  const positive = value > 0
=======
  const positive = value > 0 
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  const width = max > 0 ? `${(Math.abs(value) / max) * 100}%` : '0%'
  return (
    <li className="grid grid-cols-[minmax(0,7.5rem)_1fr_3.5rem] items-center gap-2.5 text-xs">
      <span className="truncate font-medium bn" title={word}>{word}</span>
      <span className="relative flex h-2 items-center">
        <span className="absolute left-1/2 top-0 h-full w-px bg-navy-200 dark:bg-white/15" />
        <span
          className={`absolute h-2 rounded-sm ${positive ? 'left-1/2 bg-green-500/80' : 'right-1/2 bg-red-500/80'}`}
          style={{ width: `calc(${width} / 2)` }}
        />
      </span>
      <span className={`text-right font-mono tabular-nums ${positive ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'}`}>
        {value > 0 ? '+' : ''}{value.toFixed(3)}
      </span>
    </li>
  )
}

export function EmptyExplanation({ what }) {
  return (
    <p className="rounded-lg border border-dashed px-3 py-4 text-center text-xs fl-divider fl-muted">
      No {what} values were returned for this analysis.
    </p>
  )
}

export function Legend() {
  return (
    <div className="flex flex-wrap items-center gap-4 text-[11px] fl-muted">
      <span className="flex items-center gap-1.5"><i className="h-2 w-2 rounded-sm bg-green-500" /> pushes toward Real</span>
      <span className="flex items-center gap-1.5"><i className="h-2 w-2 rounded-sm bg-red-500" /> pushes toward Fake</span>
    </div>
  )
}

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export function splitWeights(items = []) {
  const clean = items.filter((p) => Array.isArray(p) && p.length >= 2 && Number.isFinite(Number(p[1])))
    .map(([w, v]) => [String(w), Number(v)])
  const max = clean.reduce((m, [, v]) => Math.max(m, Math.abs(v)), 0)
  const sorted = [...clean].sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
  return {
    sorted,
    max,
    towardReal: sorted.filter(([, v]) => v > 0),
    towardFake: sorted.filter(([, v]) => v < 0),
  }
}
