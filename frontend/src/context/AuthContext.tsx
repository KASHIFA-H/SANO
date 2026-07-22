import { createContext, useContext, useState, ReactNode, useEffect } from 'react'
import { supabase } from '../lib/supabase'

export interface User {
  id: string
  email: string
}

interface AuthContextType {
  user: User | null
  login: (user: User) => void
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    const savedUser = localStorage.getItem('sano_user')
    return savedUser ? JSON.parse(savedUser) : null
  })

  const login = (userData: User) => {
    setUser(userData)
    localStorage.setItem('sano_user', JSON.stringify(userData))
  }

  const logout = async () => {
    setUser(null)
    localStorage.removeItem('sano_user')
    await supabase.auth.signOut()
  }

  useEffect(() => {
    // Check active session on load
    supabase.auth.getSession().then(({ data: { session } }) => {
      if (session?.user) {
        login({ id: session.user.id, email: session.user.email || '' })
      }
    })

    // Listen for auth changes (like returning from OAuth redirect)
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      if (session?.user) {
        login({ id: session.user.id, email: session.user.email || '' })
      } else {
        setUser(null)
        localStorage.removeItem('sano_user')
      }
    })

    return () => subscription.unsubscribe()
  }, [])

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
