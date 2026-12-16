import { useEffect, useRef, useState } from 'react'
import { useOutletContext, useParams } from 'react-router-dom'
import { ArrowDown } from 'lucide-react'
import ChatHeader from '../components/ChatHeader.jsx'
import ChatInput from '../components/ChatInput.jsx'
import MessageBubble from '../components/MessageBubble.jsx'
import AIResponse from '../components/AIResponse.jsx'
import TypingIndicator from '../components/TypingIndicator.jsx'
import WelcomeScreen from '../components/WelcomeScreen.jsx'
import { SkeletonMessage } from '../components/Skeleton.jsx'

export default function ChatPage() {
  const { chat, openSidebar } = useOutletContext()
  const { conversationId } = useParams()
  const scrollRef = useRef(null)
  const endRef = useRef(null)
  const [atBottom, setAtBottom] = useState(true)
  const [seed, setSeed] = useState(null)

  const { messages, loadingMessages, sending, stage, send, stop, regenerate, model, setModel, conversations } = chat
  const active = conversations.find((c) => String(c.id) === String(conversationId))
  const isEmpty = !conversationId && !messages.length

  const onScroll = () => {
    if (typeof IntersectionObserver !== 'undefined') return
    const el = scrollRef.current
    if (!el) return
    setAtBottom(el.scrollHeight - el.scrollTop - el.clientHeight < 120)
  }

  useEffect(() => {
    const root = scrollRef.current
    const target = endRef.current
    if (!root || !target || typeof IntersectionObserver === 'undefined') return

    const observer = new IntersectionObserver(
      ([entry]) => setAtBottom(entry.isIntersecting),
      { root, rootMargin: '0px 0px 120px 0px' },
    )
    observer.observe(target)
    return () => observer.disconnect()
  }, [conversationId, isEmpty, loadingMessages])

  useEffect(() => {
    if (!atBottom) return
    requestAnimationFrame(() => endRef.current?.scrollIntoView({ block: 'end' }))
  }, [messages.length, sending, atBottom])

  useEffect(() => { setAtBottom(true) }, [conversationId])

  const pick = (prompt) => setSeed({ text: `${prompt}\n\n`, nonce: Date.now() })

  return (
    <>
      <ChatHeader
        title={active?.title || 'New analysis'}
        subtitle={messages.length ? `${messages.length} message${messages.length === 1 ? '' : 's'}` : 'Paste an article to begin'}
        onOpenSidebar={openSidebar}
      />

      <div ref={scrollRef} onScroll={onScroll} className="fl-scroll relative flex-1 overflow-y-auto">
        {isEmpty ? (
          <WelcomeScreen onPick={pick} />
        ) : (
          <div className="mx-auto w-full max-w-3xl px-3 py-4 sm:px-6">
            {loadingMessages ? (
              <>
                <SkeletonMessage />
                <SkeletonMessage />
              </>
            ) : (
              messages.map((m, i) =>
                m.role === 'user' ? (
                  <MessageBubble key={m.id} message={m} />
                ) : (
                  <AIResponse
                    key={m.id}
                    message={m}
                    isLast={i === messages.length - 1 && !sending}
                    onRegenerate={regenerate}
                  />
                )
              )
            )}
            {sending && <TypingIndicator stage={stage} />}
            <div ref={endRef} className="h-2" />
          </div>
        )}

        {!atBottom && !isEmpty && (
          <button
            onClick={() => endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })}
            aria-label="Scroll to latest message"
            className="sticky bottom-4 left-1/2 z-10 grid h-9 w-9 -translate-x-1/2 place-items-center rounded-full border bg-white shadow-lift fl-divider dark:bg-navy-900"
          >
            <ArrowDown size={16} />
          </button>
        )}
      </div>

      <ChatInput
        key={`input-${conversationId || 'new'}`}
        onSend={send}
        busy={sending}
        onStop={stop}
        model={model}
        onModelChange={setModel}
        seed={seed}
      />
    </>
  )
}
