import Logo from './Logo.jsx'

export default function TypingIndicator({ stage = 'Analyzing' }) {
  return (
    <div className="flex animate-fade-in gap-3 px-1 py-3">
      <span className="grid h-8 w-8 shrink-0 place-items-center rounded-xl border border-navy-100 bg-white dark:border-white/10 dark:bg-navy-900">
        <Logo size={17} />
      </span>
      <div className="flex items-center gap-2.5 pt-1.5">
        <span className="flex gap-1" aria-hidden="true">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="h-1.5 w-1.5 animate-blink rounded-full bg-electric-500"
              style={{ animationDelay: `${i * 0.16}s` }}
            />
          ))}
        </span>
        <span className="text-sm fl-muted" role="status">{stage}…</span>
      </div>
    </div>
  )
}
