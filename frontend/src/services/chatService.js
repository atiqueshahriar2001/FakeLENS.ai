import { api, request, requestAllPages, USE_MOCK } from './api.js'
import { mockChat } from './mockBackend.js'

export const listConversations = () =>
  USE_MOCK
    ? mockChat.listConversations()
    : requestAllPages('/chat/conversations/')

export const createConversation = (title = 'New analysis', signal) =>
  USE_MOCK
    ? mockChat.createConversation(title)
    : request(() => api.post('/chat/conversations/', { title }, { signal }).then((r) => r.data))

export const getConversation = (id) =>
  USE_MOCK
    ? mockChat.listConversations().then((cs) => cs.find((c) => c.id === id))
    : request(() => api.get(`/chat/conversations/${id}/`).then((r) => r.data))

export const renameConversation = (id, title) =>
  USE_MOCK
    ? mockChat.renameConversation(id, title)
    : request(() => api.patch(`/chat/conversations/${id}/`, { title }).then((r) => r.data))

export const deleteConversation = (id) =>
  USE_MOCK ? mockChat.deleteConversation(id) : request(() => api.delete(`/chat/conversations/${id}/`))

export const getMessages = (id) =>
  USE_MOCK
    ? mockChat.getMessages(id)
    : requestAllPages(`/chat/conversations/${id}/messages/`)

<<<<<<< HEAD
=======




>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export const sendMessage = (id, content, model, signal) =>
  request(() =>
    api.post(
      `/chat/conversations/${id}/messages/`,
      { content, model: model || 'auto' },
      { signal },
    ).then((r) => r.data)
  )

export const appendLocalMessage = (id, message) => mockChat.appendMessage(id, message)
