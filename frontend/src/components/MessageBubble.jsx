import { Check, Copy } from 'lucide-react'
import { useState } from 'react'
import { useToast } from '../context/ToastContext.jsx'
import { clockTime, hasBangla } from '../utils/format.js'

export default function MessageBubble({ message }) {
  const [copied, setCopied] = useState(false)
  const toast = useToast()
  const bangla = hasBangla(message.content)

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(message.content)
      setCopied(true)
      setTimeout(() => setCopied(false), 1600)
    } catch {
      toast.error('Could not copy this message.')
    }
  }

  return (
    <div className="group flex animate-fade-up justify-end py-3">
      <div className="flex max-w-[85%] flex-col items-end gap-1 sm:max-w-[72%]">
        <div className="rounded-2xl rounded-br-md bg-electric-600 px-4 py-3 text-[14.5px] leading-relaxed text-white shadow-sm">
          <p className={`whitespace-pre-wrap break-words ${bangla ? 'bn' : ''}`}>{message.content}</p>
        </div>
        <div className="flex items-center gap-2 pr-1 opacity-0 transition group-hover:opacity-100 focus-within:opacity-100">
          <button onClick={copy} aria-label="Copy your message" className="fl-muted hover:text-electric-600">
            {copied ? <Check size={13} /> : <Copy size={13} />}
          </button>
          <time className="text-[11px] fl-muted" dateTime={message.created_at}>{clockTime(message.created_at)}</time>
        </div>
      </div>
    </div>
  )
}
