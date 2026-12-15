import axios from 'axios'
import { storageGet } from '../utils/storage.js'

<<<<<<< HEAD
const rawUseMock = String(import.meta.env.VITE_USE_MOCK ?? '').trim().toLowerCase()
if (rawUseMock !== '' && rawUseMock !== 'true' && rawUseMock !== 'false') {
  throw new Error(`Invalid VITE_USE_MOCK value: "${import.meta.env.VITE_USE_MOCK}". Expected "true" or "false".`)
}
export const USE_MOCK = rawUseMock === 'true'

const rawApiBaseUrl = String(import.meta.env.VITE_API_BASE_URL ?? '').trim()
if (!USE_MOCK && !rawApiBaseUrl) {
  throw new Error('Missing required environment variable: VITE_API_BASE_URL.')
}
export const API_BASE_URL = rawApiBaseUrl
=======
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV ? 'http://127.0.0.1:8000/api' : '/api')

export const USE_MOCK = String(import.meta.env.VITE_USE_MOCK).toLowerCase() === 'true'
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

export const TOKEN_KEY = 'fakelens.token'

export const api = axios.create({
  baseURL: API_BASE_URL,
<<<<<<< HEAD
  timeout: 180000,
=======
  timeout: 180000, 
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  headers: { 'Content-Type': 'application/json' },
  withCredentials: false,
})

api.interceptors.request.use((config) => {
  const token = storageGet(TOKEN_KEY)
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export const isCanceled = (error) =>
  error?.code === 'ERR_CANCELED' || error?.code === 'ABORT_ERR' ||
  error?.name === 'CanceledError' || error?.name === 'AbortError' || error?.__canceled === true

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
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
  const flatten = (v) => (Array.isArray(v) ? v.join(' ') : String(v))

  if (!res) {
    message = error?.code === 'ECONNABORTED'
      ? 'The request timed out. Analysis can take a while on CPU — try a shorter article.'
      : 'Cannot reach the FakeLENS.ai API. Is the Django server running?'
  } else if (res.status === 401) {
    message = 'Your session has expired. Please sign in again.'
  } else if (res.status === 403) {
    message = 'You do not have permission to do that.'
  } else if (res.status === 404) {
    message = 'That resource no longer exists.'
  } else if (res.status === 429) {
    message = 'Too many requests. Please wait a moment and try again.'
  } else if (res.status === 503 && res.data?.detail) {
    message = flatten(res.data.detail)
  } else if (res.status >= 500) {
    message = 'The server hit an error while processing this request.'
  } else if (res.data) {
    const d = res.data
    if (typeof d === 'string') message = d
    else if (d.detail) message = flatten(d.detail)
    else if (d.error) message = flatten(d.error)
    else if (typeof d === 'object') {
      fields = Object.fromEntries(Object.entries(d).map(([k, v]) => [k, flatten(v)]))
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

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export async function requestAllPages(path) {
  return request(async () => {
    const items = []
    const visited = new Set()
    let url = path
    while (url) {
      if (visited.has(url)) {
        const error = new Error('The API repeated a pagination link.')
        error.__fakelens = true
        error.fields = {}
        throw error
      }
      visited.add(url)
      const { data } = await api.get(url)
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
      url = data.next
    }
    return items
  })
}
