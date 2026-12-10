export function SkeletonLine({ className = '' }) {
  return <div className={`fl-skeleton h-3.5 ${className}`} />
}

export function SkeletonMessage() {
  return (
    <div className="flex gap-3 py-4">
      <div className="fl-skeleton h-8 w-8 shrink-0 rounded-xl" />
      <div className="flex-1 space-y-2.5">
        <SkeletonLine className="w-1/3" />
        <SkeletonLine className="w-11/12" />
        <SkeletonLine className="w-9/12" />
      </div>
    </div>
  )
}

export function SkeletonList({ rows = 6 }) {
  return (
    <div className="space-y-2 px-2">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="fl-skeleton h-9 w-full rounded-xl" style={{ opacity: 1 - i * 0.12 }} />
      ))}
    </div>
  )
}

export function SkeletonCard() {
  return (
    <div className="fl-card space-y-3 p-5">
      <SkeletonLine className="w-1/4" />
      <div className="fl-skeleton h-24 w-full rounded-xl" />
      <SkeletonLine className="w-2/3" />
    </div>
  )
}
