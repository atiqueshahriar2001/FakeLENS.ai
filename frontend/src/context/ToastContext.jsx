import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react'
import { AlertTriangle, CheckCircle2, Info, X, XCircle } from 'lucide-react'

const ToastContext = createContext(null)

const ICONS = { success: CheckCircle2, error: XCircle, warning: AlertTriangle, info: Info }
const TONES = {
  success: 'border-green-500/30 bg-green-50 text-green-800 dark:bg-green-500/10 dark:text-green-200',
  error: 'border-red-500/30 bg-red-50 text-red-800 dark:bg-red-500/10 dark:text-red-200',
  warning: 'border-amber-500/30 bg-amber-50 text-amber-900 dark:bg-amber-500/10 dark:text-amber-200',
  info: 'border-electric-500/30 bg-electric-50 text-electric-800 dark:bg-electric-500/10 dark:text-electric-200',
}

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([])
  const timers = useRef(new Map())
  const nextId = useRef(0)

  const dismiss = useCallback((id) => {
    clearTimeout(timers.current.get(id))
    timers.current.delete(id)
    setToasts((t) => t.filter((x) => x.id !== id))
  }, [])

  useEffect(() => () => {
    for (const timer of timers.current.values()) clearTimeout(timer)
    timers.current.clear()
  }, [])

  const push = useCallback(
    (message, type = 'info', ms = 4200) => {
      const id = ++nextId.current
      setToasts((t) => [...t, { id, message, type }])
      if (ms) {
        const timer = setTimeout(() => {
          timers.current.delete(id)
          setToasts((t) => t.filter((x) => x.id !== id))
        }, ms)
        timers.current.set(id, timer)
      }
      return id
    },
    [dismiss]
  )

  const api = useMemo(
    () => ({
      push,
      dismiss,
      success: (m, ms) => push(m, 'success', ms),
      error: (m, ms) => push(m, 'error', ms ?? 6000),
      warning: (m, ms) => push(m, 'warning', ms),
      info: (m, ms) => push(m, 'info', ms),
    }),
    [push, dismiss]
  )

  return (
    <ToastContext.Provider value={api}>
      {children}
      <div
        aria-live="polite"
        aria-atomic="true"
        className="pointer-events-none fixed bottom-4 right-4 z-[60] flex w-[min(92vw,22rem)] flex-col gap-2"
      >
        {toasts.map((t) => {
          const Icon = ICONS[t.type] ?? Info
          return (
            <div
              key={t.id}
              role="status"
              className={`pointer-events-auto flex animate-fade-up items-start gap-2.5 rounded-xl border px-3.5 py-3 text-sm shadow-lift backdrop-blur ${TONES[t.type]}`}
            >
              <Icon size={17} className="mt-px shrink-0" />
              <p className="flex-1 leading-snug">{t.message}</p>
              <button onClick={() => dismiss(t.id)} aria-label="Dismiss notification" className="shrink-0 opacity-60 hover:opacity-100">
                <X size={15} />
              </button>
            </div>
          )
        })}
      </div>
    </ToastContext.Provider>
  )
}

export function useToast() {
  const ctx = useContext(ToastContext)
  if (!ctx) throw new Error('useToast must be used inside <ToastProvider>')
  return ctx
}
