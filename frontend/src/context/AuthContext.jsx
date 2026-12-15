import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import * as authService from '../services/authService.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [booting, setBooting] = useState(true)

<<<<<<< HEAD
=======
  
  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
  useEffect(() => {
    let alive = true
    ;(async () => {
      try {
        if (authService.getToken()) {
          const profile = await authService.profile()
          if (alive) setUser(profile)
        }
      } catch (error) {
<<<<<<< HEAD
=======
        
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        if (error.status === 401) authService.clearToken()
      } finally {
        if (alive) setBooting(false)
      }
    })()
    return () => { alive = false }
  }, [])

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
    } catch {
<<<<<<< HEAD
=======
      
      
      
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    } finally {
      setUser(null)
    }
  }, [])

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
