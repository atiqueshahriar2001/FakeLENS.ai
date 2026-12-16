import axios from 'axios'
import { storageGet, storageRemove } from '../utils/storage.js'

const rawUseMock = String(import.meta.env.VITE_USE_MOCK ?? '').trim().toLowerCase()
if (rawUseMock !== '' && rawUseMock !== 'true' && rawUseMock !== 'false') {
  throw new Error(`Invalid VITE_USE_MOCK value: "${import.meta.env.VITE_USE_MOCK}". Expected "true" or "false".`)
}
export const USE_MOCK = rawUseMock === 'true'

const rawApiBaseUrl = String(import.meta.env.VITE_API_BASE_URL ?? '').trim()
if (!USE_MOCK && !rawApiBaseUrl && !import.meta.env.DEV) {
  throw new Error('Missing required environment variable: VITE_API_BASE_URL.')
}
export const API_BASE_URL = rawApiBaseUrl || (import.meta.env.DEV ? 'http://127.0.0.1:8000/api' : '')

export const TOKEN_KEY = 'fakelens.token'

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 240000,
  headers: { 'Content-Type': 'application/json' },
  withCredentials: false,
})

api.interceptors.request.use((config) => {
  const token = storageGet(TOKEN_KEY)
  config.__fakelensToken = token || null
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

export const isCanceled = (error) =>
  error?.code === 'ERR_CANCELED' || error?.code === 'ABORT_ERR' ||
  error?.name === 'CanceledError' || error?.name === 'AbortError' || error?.__canceled === true

function flattenError(value) {
  if (Array.isArray(value)) return value.map(flattenError).filter(Boolean).join(' ')
  if (value && typeof value === 'object') {
    return Object.entries(value)
      .map(([key, nested]) => `${key}: ${flattenError(nested)}`)
      .filter((entry) => !entry.endsWith(': '))
      .join('; ')
  }
  return value == null ? '' : String(value)
}

export function toApiError(error) {
  if (error?.__fakelens) return error
  if (isCanceled(error)) {
    const canceled = new Error('Request cancelled.')
    canceled.__fakelens = true
    canceled.__canceled = true
    canceled.fields = {}
    return canceled
  }
  const res = error?.response
  let message = 'Something went wrong. Please try again.'
  let fields = {}
  const authDetail = flattenError(res?.data?.detail).trim().toLowerCase()
  const authenticationFailure = res?.status === 401 ||
    authDetail === 'authentication credentials were not provided.' ||
    authDetail.startsWith('invalid token')

  if (!res) {
    message = error?.code === 'ECONNABORTED'
      ? 'The request timed out. Analysis can take a while on CPU — try a shorter article or retry.'
      : 'Cannot reach the FakeLENS.ai API. Is the Django server running?'
  } else if (authenticationFailure) {
    message = 'Your session has expired. Please sign in again.'
    const requestToken = error?.config?.__fakelensToken
    const currentToken = storageGet(TOKEN_KEY)
    if ((!requestToken && !currentToken) || requestToken === currentToken) {
      if (requestToken) storageRemove(TOKEN_KEY)
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new Event('fakelens:unauthorized'))
      }
    }
  } else if (res.status === 403) {
    message = 'You do not have permission to do that.'
  } else if (res.status === 404) {
    message = 'That resource no longer exists.'
  } else if (res.status === 429) {
    message = 'Too many requests. Please wait a moment and try again.'
  } else if (res.status === 503 && res.data?.detail) {
    message = flattenError(res.data.detail)
  } else if (res.status >= 500) {
    message = 'The server hit an error while processing this request.'
  } else if (res.data) {
    const d = res.data
    if (typeof d === 'string') message = d
    else if (d.detail) message = flattenError(d.detail)
    else if (d.error) message = flattenError(d.error)
    else if (typeof d === 'object') {
      fields = Object.fromEntries(Object.entries(d).map(([k, v]) => [k, flattenError(v)]))
      message = Object.values(fields)[0] || message
    }
  }

  const err = new Error(message)
  err.__fakelens = true
  err.status = res?.status
  err.fields = fields
  return err
}

export async function request(fn) {
  try {
    return await fn()
  } catch (e) {
    throw toApiError(e)
  }
}

export async function requestAllPages(path) {
  return request(async () => {
    const items = []
    const visited = new Set()
    const baseUrl = new URL(API_BASE_URL, window.location.href)
    const basePath = baseUrl.pathname.replace(/\/+$/, '')
    const isInApi = (candidate) =>
      candidate.origin === baseUrl.origin &&
      (!basePath || candidate.pathname === basePath || candidate.pathname.startsWith(`${basePath}/`))
    let url
    try {
      const requestBase = new URL(baseUrl)
      requestBase.pathname = `${basePath}/`
      url = new URL(String(path).replace(/^\/+/, ''), requestBase)
    } catch {
      const error = new Error('The API returned an invalid pagination link.')
      error.__fakelens = true
      error.fields = {}
      throw error
    }

    while (url) {
      if (!isInApi(url)) {
        const error = new Error('The API returned a pagination link outside its configured endpoint.')
        error.__fakelens = true
        error.fields = {}
        throw error
      }
      if (visited.has(url.href)) {
        const error = new Error('The API repeated a pagination link.')
        error.__fakelens = true
        error.fields = {}
        throw error
      }
      visited.add(url.href)
      const { data } = await api.get(url.href)
      if (Array.isArray(data)) {
        items.push(...data)
        break
      }
      if (!Array.isArray(data?.results)) {
        const error = new Error('The API returned an invalid paginated response.')
        error.__fakelens = true
        error.fields = {}
        throw error
      }
      items.push(...data.results)
      if (data.next == null || data.next === '') {
        url = null
        continue
      }
      if (typeof data.next !== 'string') {
        const error = new Error('The API returned an invalid pagination link.')
        error.__fakelens = true
        error.fields = {}
        throw error
      }
      try {
        url = new URL(data.next, url)
      } catch {
        const error = new Error('The API returned an invalid pagination link.')
        error.__fakelens = true
        error.fields = {}
        throw error
      }
    }
    return items
  })
}
