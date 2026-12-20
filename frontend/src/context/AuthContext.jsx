import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import * as authService from '../services/authService.js'
import { useToast } from './ToastContext.jsx'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [booting, setBooting] = useState(true)
  const toast = useToast()

  useEffect(() => {
    let alive = true
    const handleUnauthorized = () => setUser(null)
    window.addEventListener('fakelens:unauthorized', handleUnauthorized)
    const bootToken = authService.getToken()
    ;(async () => {
      try {
        if (bootToken) {
          const profile = await authService.profile()
          if (alive) setUser(profile)
        }
      } catch (error) {
        if (error?.status === 401 && authService.getToken() === bootToken) authService.clearToken()
        else if (bootToken) {
          toast.warning('Could not verify your saved session. Check your connection and reload to try again.')
        }
      } finally {
        if (alive) setBooting(false)
      }
    })()
    return () => {
      alive = false
      window.removeEventListener('fakelens:unauthorized', handleUnauthorized)
    }
  }, [toast])

  const login = useCallback(async (credentials) => {
    const { user: u } = await authService.login(credentials)
    setUser(u)
    return u
  }, [])

  const register = useCallback(async (payload) => {
    const { user: u } = await authService.register(payload)
    setUser(u)
    return u
  }, [])

  const logout = useCallback(async () => {
    try {
      await authService.logout()
    } catch (error) {
      if (error?.status !== 401) {
        toast.warning(
          'Signed out on this device, but the server could not revoke your token. Reconnect and sign in again to retry sign-out.'
        )
      }
    } finally {
      setUser(null)
    }
  }, [toast])

  const value = useMemo(
    () => ({ user, setUser, booting, login, register, logout, isAuthenticated: !!user }),
    [user, booting, login, register, logout]
  )
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}
