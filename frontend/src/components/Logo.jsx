<<<<<<< HEAD
=======




>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default function Logo({ size = 28, className = '' }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" fill="none" className={className} aria-hidden="true">
      <defs>
        <linearGradient id="fl-ring" x1="4" y1="4" x2="26" y2="26" gradientUnits="userSpaceOnUse">
          <stop stopColor="#22d3ee" />
          <stop offset="1" stopColor="#2563eb" />
        </linearGradient>
      </defs>
      <circle cx="13.6" cy="13.6" r="8.4" stroke="url(#fl-ring)" strokeWidth="2.6" />
      <path d="M9.4 13.6h8.4M13.6 9.4v8.4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" opacity=".75" />
      <circle cx="13.6" cy="13.6" r="2.1" fill="#22d3ee" />
      <path d="M20.2 20.2l5.6 5.6" stroke="url(#fl-ring)" strokeWidth="3.2" strokeLinecap="round" />
    </svg>
  )
}

export function Wordmark({ size = 28, compact = false, className = '' }) {
  return (
    <span className={`flex items-center gap-2.5 ${className}`}>
      <Logo size={size} className="text-navy-700 dark:text-navy-200" />
      {!compact && (
        <span className="text-[15px] font-semibold tracking-tight">
          Fake<span className="text-electric-600 dark:text-electric-400">LENS</span>
          <span className="fl-muted font-normal">.ai</span>
        </span>
      )}
    </span>
  )
}
