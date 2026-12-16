import { ArrowUp, Loader2, Paperclip, Square, X } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import { MODEL_REGISTRY } from '../services/detectionService.js'
import { useToast } from '../context/ToastContext.jsx'
import { hasBangla } from '../utils/format.js'

const MAX_CHARS = 20000
const MIN_CHARS = 2
const ACCEPT = '.txt,.md,text/plain,text/markdown'
const MAX_FILE_BYTES = 1024 * 1024

function removeFileText(value, attachment) {
  const index = value.lastIndexOf(attachment.text)
  if (index < 0) return null
  const separator = attachment.separator
  const start = separator && value.slice(0, index).endsWith(separator)
    ? index - separator.length
    : index
  return value.slice(0, start) + value.slice(index + attachment.text.length)
}

export default function ChatInput({ onSend, busy = false, onStop, model, onModelChange, autoFocus = true, seed = null }) {
  const [value, setValue] = useState('')
  const [attachment, setAttachment] = useState(null)
  const [error, setError] = useState('')
  const [loadingFile, setLoadingFile] = useState(false)
  const areaRef = useRef(null)
  const fileRef = useRef(null)
  const valueRef = useRef('')
  const toast = useToast()

  const setDraft = useCallback((next) => {
    const updated = typeof next === 'function' ? next(valueRef.current) : next
    valueRef.current = updated
    setValue(updated)
  }, [])

  useEffect(() => {
    if (typeof CSS !== 'undefined' && CSS.supports('field-sizing', 'content')) return
    const el = areaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 232)}px`
  }, [value])

  useEffect(() => { if (autoFocus) areaRef.current?.focus() }, [autoFocus])

  useEffect(() => {
    if (!seed?.text) return
    setDraft(seed.text)
    const el = areaRef.current
    if (el) {
      el.focus()
      requestAnimationFrame(() => el.setSelectionRange(el.value.length, el.value.length))
    }
  }, [seed?.nonce, seed?.text])

  const validate = (text) => {
    const trimmed = text.trim()
    if (trimmed.length < MIN_CHARS) return 'Enter a news article or a question first.'
    if (trimmed.length > MAX_CHARS) return `That is ${trimmed.length.toLocaleString()} characters. Please keep it under ${MAX_CHARS.toLocaleString()}.`
    return ''
  }

  const submit = () => {
    if (busy) return
    const problem = validate(value)
    if (problem) { setError(problem); return }
    setError('')
    onSend(value.trim())
    setDraft('')
    setAttachment(null)
    requestAnimationFrame(() => areaRef.current?.focus())
  }

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault()
      submit()
    }
  }

  const onPickFile = async (e) => {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file) return
    if (attachment) {
      toast.info('Remove the current file before loading another one.')
      return
    }
    const okType = /\.(txt|md)$/i.test(file.name) || file.type.startsWith('text/')
    if (!okType) { toast.error('Only plain text (.txt) and Markdown (.md) files can be read in the browser.'); return }
    if (file.size > MAX_FILE_BYTES) { toast.error('That file is larger than 1 MB.'); return }
    setLoadingFile(true)
    try {
      const text = await file.text()
      if (!text.trim()) { toast.error('That file is empty.'); return }
      const current = valueRef.current
      const separator = current ? '\n\n' : ''
      const combined = `${current}${separator}${text}`
      if (combined.length > MAX_CHARS) {
        toast.error(`The file and current message exceed the ${MAX_CHARS.toLocaleString()} character limit.`)
        return
      }
      setDraft(combined)
      setAttachment({ name: file.name, text, separator })
      setError('')
      toast.success(`Loaded ${file.name} into the message.`)
    } catch {
      toast.error('That file could not be read.')
    } finally {
      setLoadingFile(false)
    }
  }

  const count = value.trim().length
  const near = count > MAX_CHARS * 0.9

  return (
    <div className="px-3 pb-3 sm:px-6 sm:pb-5">
      <div className="mx-auto w-full max-w-3xl">
        <div className="mb-2 flex items-center justify-between gap-3 px-1">
          <label className="flex items-center gap-2 text-[11px] fl-muted">
            <span className="hidden sm:inline">Classifier</span>
            <select
              value={model}
              onChange={(e) => onModelChange(e.target.value)}
              aria-label="Classification model"
              className="rounded-lg border border-navy-200 bg-white px-2 py-1 text-[11px] font-medium dark:border-white/15 dark:bg-navy-900"
            >
              {MODEL_REGISTRY.map((m) => (
                <option key={m.key} value={m.key}>{m.label}</option>
              ))}
            </select>
          </label>
          {hasBangla(value) && (
            <span className="fl-chip bg-cyanx-500/10 text-cyanx-600 dark:text-cyanx-300">বাংলা detected</span>
          )}
        </div>

        {attachment && (
          <div className="mb-2 flex items-center gap-2 px-1">
            <span className="fl-chip bg-navy-100 text-navy-600 dark:bg-white/10 dark:text-navy-200">
              <Paperclip size={11} /> {attachment.name}
              <button
                onClick={() => {
                  const updated = removeFileText(valueRef.current, attachment)
                  if (updated === null) {
                    toast.info('The loaded file text was edited; remove it from the message manually.')
                    return
                  }
                  setDraft(updated)
                  setAttachment(null)
                }}
                aria-label="Remove attachment"
                className="ml-1 opacity-60 hover:opacity-100"
              >
                <X size={11} />
              </button>
            </span>
          </div>
        )}

        <div
          className={`relative rounded-2xl border bg-white shadow-card transition-colors dark:bg-navy-900
            ${error ? 'border-red-400 dark:border-red-500/60' : 'border-navy-200 focus-within:border-electric-500 dark:border-white/15 dark:focus-within:border-electric-500'}`}
        >
          <textarea
            ref={areaRef}
            rows={1}
            value={value}
            disabled={busy}
            onChange={(e) => { setDraft(e.target.value); if (error) setError('') }}
            onKeyDown={onKeyDown}
            placeholder="Paste a news article or ask FakeLENS.ai anything..."
            aria-label="Message FakeLENS.ai"
            aria-invalid={!!error}
            className="fl-scroll [field-sizing:content] max-h-[232px] w-full resize-none rounded-2xl bg-transparent py-3.5 pl-4 pr-24 text-[14.5px] leading-relaxed outline-none placeholder:text-navy-400 disabled:opacity-60 bn"
          />

          <div className="absolute bottom-2 right-2 flex items-center gap-1">
            <input ref={fileRef} type="file" accept={ACCEPT} onChange={onPickFile} className="hidden" aria-hidden="true" tabIndex={-1} />
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              disabled={busy || loadingFile || !!attachment}
              title={attachment ? 'Remove the current file before loading another' : 'Attach a .txt or .md article'}
              aria-label="Attach a text file"
              className="fl-btn-ghost h-9 w-9 !px-0"
            >
              <Paperclip size={16} />
            </button>
            {busy ? (
              <button type="button" onClick={onStop} title="Stop" aria-label="Stop generating" className="fl-btn h-9 w-9 bg-navy-800 text-white hover:bg-navy-900 dark:bg-white/15">
                {onStop ? <Square size={13} /> : <Loader2 size={15} className="animate-spin" />}
              </button>
            ) : (
              <button
                type="button"
                onClick={submit}
                disabled={count < MIN_CHARS}
                title="Send (Enter)"
                aria-label="Send message"
                className="fl-btn h-9 w-9 bg-electric-600 text-white hover:bg-electric-700 disabled:bg-navy-200 disabled:text-navy-400 dark:disabled:bg-white/10"
              >
                <ArrowUp size={16} />
              </button>
            )}
          </div>
        </div>

        <div className="mt-2 flex items-start justify-between gap-3 px-1">
          <p className={`text-[11px] leading-relaxed ${error ? 'text-red-600 dark:text-red-400' : 'fl-muted'}`} role={error ? 'alert' : undefined}>
            {error || 'AI-generated analysis may contain errors. Always verify important claims using reliable sources.'}
          </p>
          <span className={`shrink-0 font-mono text-[11px] tabular-nums ${near ? 'text-amber-600' : 'fl-muted'}`}>
            {count.toLocaleString()}/{MAX_CHARS.toLocaleString()}
          </span>
        </div>
        <p className="mt-1 hidden px-1 text-[11px] fl-muted sm:block">
          Enter to send · Shift + Enter for a new line
        </p>
      </div>
    </div>
  )
}
