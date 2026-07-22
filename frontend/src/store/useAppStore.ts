import { create } from 'zustand'
import { Session, Message } from '../types'

interface AppState {
  sessions: Session[]
  currentSession: Session | null
  loading: boolean
  error: string | null
  
  setSessions: (sessions: Session[]) => void
  setCurrentSession: (session: Session | null) => void
  addSession: (session: Session) => void
  removeSession: (id: string) => void
  addMessage: (message: Message) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
}

export const useAppStore = create<AppState>((set) => ({
  sessions: [],
  currentSession: null,
  loading: false,
  error: null,

  setSessions: (sessions) => set({ sessions }),
  setCurrentSession: (session) => set({ currentSession: session }),
  addSession: (session) => set((state) => ({
    sessions: [session, ...state.sessions]
  })),
  removeSession: (id) => set((state) => ({
    sessions: state.sessions.filter(s => s.id !== id)
  })),
  addMessage: (message) => set((state) => ({
    currentSession: state.currentSession ? {
      ...state.currentSession,
      messages: [...state.currentSession.messages, message]
    } : null
  })),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
}))
