import { api, request, TOKEN_KEY, USE_MOCK } from './api.js'
import { mockAuth } from './mockBackend.js'
import { storageGet, storageRemove, storageSet } from '../utils/storage.js'

export const getToken = () => storageGet(TOKEN_KEY)
export const setToken = (t) => storageSet(TOKEN_KEY, t)
export const clearToken = () => storageRemove(TOKEN_KEY)

export async function login({ username, password }) {
  const data = USE_MOCK
    ? await mockAuth.login({ username, password })
    : await request(() => api.post('/auth/login/', { username, password }).then((r) => r.data))
  if (data.token) setToken(data.token)
  return data
}

export async function register({ username, email, password, password2 }) {
  const data = USE_MOCK
    ? await mockAuth.register({ username, email })
    : await request(() => api.post('/auth/register/', { username, email, password, password2 }).then((r) => r.data))
  if (data.token) setToken(data.token)
  return data
}

export async function profile() {
  if (USE_MOCK) return mockAuth.profile()
  return request(() => api.get('/auth/profile/').then((r) => r.data))
}

export async function logout() {
  try {
    if (!USE_MOCK) await request(() => api.post('/auth/logout/'))
  } finally {
    clearToken()
  }
}
