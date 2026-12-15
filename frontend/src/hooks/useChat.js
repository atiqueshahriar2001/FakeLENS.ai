import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import * as chatService from '../services/chatService.js'
import * as detectionService from '../services/detectionService.js'
import { isCanceled, USE_MOCK } from '../services/api.js'
import { useToast } from '../context/ToastContext.jsx'
import { storageGet, storageSet } from '../utils/storage.js'

const MODEL_KEY = 'fakelens.model'

<<<<<<< HEAD
=======








>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default function useChat(conversationId) {
  const navigate = useNavigate()
  const toast = useToast()

  const [conversations, setConversations] = useState([])
  const [loadingConversations, setLoadingConversations] = useState(true)
  const [messages, setMessages] = useState([])
  const [loadingMessages, setLoadingMessages] = useState(false)
  const [sending, setSending] = useState(false)
  const [stage, setStage] = useState('Analyzing')
  const [model, setModel] = useState(() => storageGet(MODEL_KEY) || 'auto')

  const abortRef = useRef(null)
  const sendLockRef = useRef(false)
  const activeConversationIdRef = useRef(conversationId || null)
<<<<<<< HEAD
=======
  
  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  const skipLoadRef = useRef(null)

  useEffect(() => { storageSet(MODEL_KEY, model) }, [model])
  useEffect(() => { activeConversationIdRef.current = conversationId || null }, [conversationId])

  const refreshConversations = useCallback(async () => {
    try {
      setConversations(await chatService.listConversations())
    } catch (e) {
      toast.error(e.message)
    } finally {
      setLoadingConversations(false)
    }
  }, [toast])

  useEffect(() => { refreshConversations() }, [refreshConversations])

<<<<<<< HEAD
=======
  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  useEffect(() => {
    let alive = true
    if (!conversationId) { setMessages([]); return }
    if (skipLoadRef.current != null && String(skipLoadRef.current) === String(conversationId)) {
      skipLoadRef.current = null
      return
    }
    setLoadingMessages(true)
    ;(async () => {
      try {
        const rows = await chatService.getMessages(conversationId)
        if (alive) setMessages(rows)
      } catch (e) {
        if (alive) { toast.error(e.message); setMessages([]) }
      } finally {
        if (alive) setLoadingMessages(false)
      }
    })()
    return () => { alive = false }
  }, [conversationId, toast])

  const newChat = useCallback(() => {
    activeConversationIdRef.current = null
    abortRef.current?.abort()
    setMessages([])
    navigate('/')
  }, [navigate])

  const renameConversation = useCallback(async (id, title) => {
<<<<<<< HEAD
    setConversations((cs) => cs.map((c) => (c.id === id ? { ...c, title } : c)))
=======
    setConversations((cs) => cs.map((c) => (c.id === id ? { ...c, title } : c))) 
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    try {
      await chatService.renameConversation(id, title)
    } catch (e) {
      toast.error(e.message)
      refreshConversations()
    }
  }, [toast, refreshConversations])

  const deleteConversation = useCallback(async (id) => {
    try {
      await chatService.deleteConversation(id)
      setConversations((cs) => cs.filter((c) => c.id !== id))
      if (String(id) === String(conversationId)) newChat()
      toast.success('Conversation deleted.')
    } catch (e) {
      toast.error(e.message)
    }
  }, [conversationId, newChat, toast])

  const send = useCallback(async (text) => {
    if (!text?.trim() || sending || sendLockRef.current) return
    sendLockRef.current = true

    let convId = conversationId
    const controller = USE_MOCK ? null : new AbortController()
    if (controller) abortRef.current = controller
    setSending(true)
    setStage('Analyzing')

    const optimisticUser = {
      id: `tmp-${Date.now()}`,
      role: 'user',
      content: text,
      created_at: new Date().toISOString(),
      pending: true,
    }
    setMessages((m) => [...m, optimisticUser])

    try {
<<<<<<< HEAD
=======
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
      if (!convId) {
        const conv = await chatService.createConversation(
          text.trim().split('\n')[0].slice(0, 56) || 'New analysis',
          controller?.signal,
        )
        convId = conv.id
        activeConversationIdRef.current = conv.id
        skipLoadRef.current = conv.id
        setConversations((cs) => [conv, ...cs])
        navigate(`/c/${conv.id}`, { replace: true })
      }

      if (USE_MOCK) {
        await chatService.appendLocalMessage(convId, { role: 'user', content: text })
        setStage('Running the classifier')
        const result = await detectionService.analyze({ text, model, conversation: convId })
        const assistant = await chatService.appendLocalMessage(convId, {
          role: 'assistant',
          content:
            'Demo mode is on, so no model was called and this text has not been analysed. ' +
            'The card below shows the layout FakeLENS.ai uses for a real classification: predicted label, ' +
            'probabilities, the model that ran, and the LIME/SHAP evidence behind it.',
          detection_result: result,
        })
        if (String(activeConversationIdRef.current) === String(convId)) {
          setMessages((m) => m.filter((x) => x.id !== optimisticUser.id).concat(
            { ...optimisticUser, id: `u-${assistant.id}`, pending: false }, assistant
          ))
        }
      } else {
        if (controller.signal.aborted) {
          const canceled = new Error('Request cancelled.')
          canceled.name = 'AbortError'
          throw canceled
        }
        setStage('Classifying, then building LIME/SHAP evidence')
        const turn = await chatService.sendMessage(convId, text, model, controller.signal)
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        const userMsg = turn.user_message || { ...optimisticUser, pending: false }
        const assistantMsg = turn.assistant_message || turn
        if (String(activeConversationIdRef.current) === String(convId)) {
          setMessages((m) => m.filter((x) => x.id !== optimisticUser.id).concat(userMsg, assistantMsg))
        }
      }

      refreshConversations()
    } catch (e) {
      setMessages((m) => m.filter((x) => x.id !== optimisticUser.id))
<<<<<<< HEAD
=======
      
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
      if (isCanceled(e)) {
        toast.info('Analysis stopped.')
        refreshConversations()
      } else {
        toast.error(e.message)
      }
    } finally {
      if (abortRef.current === controller) abortRef.current = null
      sendLockRef.current = false
      setSending(false)
    }
  }, [conversationId, model, navigate, refreshConversations, sending, toast])

  const stop = useCallback(() => {
    abortRef.current?.abort()
  }, [])

  const regenerate = useCallback(async () => {
    if (sending) return
    const lastUser = [...messages].reverse().find((m) => m.role === 'user')
    if (!lastUser) return
<<<<<<< HEAD
=======
    
    
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    await send(lastUser.content)
  }, [messages, send, sending])

  return {
    conversations, loadingConversations, refreshConversations,
    messages, loadingMessages,
    sending, stage, send, stop, regenerate,
    model, setModel,
    newChat, renameConversation, deleteConversation,
  }
}
