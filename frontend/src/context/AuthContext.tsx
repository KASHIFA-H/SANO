import { createContext, useContext, useState, ReactNode, useEffect } from 'react'
import { supabase } from '../lib/supabase'

export interface User {
  id: string
  email: string
}

interface AuthContextType {
  user: User | null
  isLoading: boolean
  login: (user: User) => void
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    const savedUser = localStorage.getItem('sano_user')
    return savedUser ? JSON.parse(savedUser) : null
  })
  // Start as loading only if we have a token but need to verify
  const [isLoading, setIsLoading] = useState(true)

  const login = (userData: User) => {
    setUser(userData)
    localStorage.setItem('sano_user', JSON.stringify(userData))
  }

  const logout = async () => {
    setUser(null)
    localStorage.removeItem('sano_user')
    localStorage.removeItem('auth_token')
    await supabase.auth.signOut()
  }

  useEffect(() => {
    // Check active Supabase session on load
    supabase.auth.getSession().then(({ data: { session } }) => {
      if (session?.user) {
        login({ id: session.user.id, email: session.user.email || '' })
      }
      // Auth check is done — whether or not there's a supabase session,
      // if sano_user is already in localStorage, the user is considered logged in
      setIsLoading(false)
    })

    // Listen for auth changes (like returning from OAuth redirect)
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      if (session?.user) {
        login({ id: session.user.id, email: session.user.email || '' })
      } else {
        // Only wipe the user if there is no SANO backend token
        if (!localStorage.getItem('auth_token')) {
          setUser(null)
          localStorage.removeItem('sano_user')
        }
      }
    })

    return () => subscription.unsubscribe()
  }, [])

  return (
    <AuthContext.Provider value={{ user, isLoading, login, logout }}>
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
