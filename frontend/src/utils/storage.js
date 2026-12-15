<<<<<<< HEAD
=======



>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
const memory = new Map()
const removed = new Set()

export function storageGet(key) {
  if (removed.has(key)) return null
  if (memory.has(key)) return memory.get(key)
  try {
    const value = globalThis.localStorage?.getItem(key) ?? null
    if (value !== null) memory.set(key, value)
    return value
  } catch {
    return null
  }
}

export function storageSet(key, value) {
  const text = String(value)
  removed.delete(key)
  memory.set(key, text)
  try {
    globalThis.localStorage?.setItem(key, text)
  } catch {
<<<<<<< HEAD
=======
    
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  }
}

export function storageRemove(key) {
  removed.add(key)
  memory.delete(key)
  try {
    globalThis.localStorage?.removeItem(key)
  } catch {
<<<<<<< HEAD
=======
    
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  }
}
