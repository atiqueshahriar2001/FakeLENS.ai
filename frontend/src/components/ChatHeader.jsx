import { AlertTriangle, Menu } from 'lucide-react'
import { USE_MOCK } from '../services/api.js'
import { Wordmark } from './Logo.jsx'

export default function ChatHeader({ title, subtitle, onOpenSidebar }) {
  return (
    <header className="sticky top-0 z-20 border-b bg-white/85 backdrop-blur fl-divider dark:bg-navy-950/85">
      <div className="flex items-center gap-3 px-3 py-2.5 sm:px-6">
        <button onClick={onOpenSidebar} aria-label="Open sidebar" className="fl-btn-ghost h-9 w-9 !px-0 md:hidden">
          <Menu size={18} />
        </button>

        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[14px] font-semibold bn">{title || 'New analysis'}</h1>
          {subtitle && <p className="truncate text-[11px] fl-muted">{subtitle}</p>}
        </div>

        <span className="md:hidden"><Wordmark size={22} compact /></span>
      </div>

      {USE_MOCK && (
        <div className="flex items-center gap-2 border-t border-amber-500/20 bg-amber-50 px-3 py-1.5 text-[11px] text-amber-900 fl-divider dark:bg-amber-500/10 dark:text-amber-200 sm:px-6">
          <AlertTriangle size={12} className="shrink-0" />
          <p>
            <strong className="font-semibold">Demo mode</strong> — no trained model is connected, so nothing is actually classified.
            Set <code className="rounded bg-amber-500/15 px-1 font-mono">VITE_USE_MOCK=false</code> and start the Django backend for real analysis.
          </p>
        </div>
      )}
    </header>
  )
}
