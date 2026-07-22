export interface Message {
  id: string
  content: string
  role: 'user' | 'assistant'
  timestamp: string
}

export interface Session {
  id: string
  title: string
  messages: Message[]
  created_at: string
  updated_at: string
}

export interface User {
  id: string
  email: string
  name: string
  role: string
}

export interface ChatResponse {
  message: string
  intent: string
  resolution: string
}

export interface DashboardStats {
  total_sessions: number
  total_messages: number
  avg_resolution_time: number
  user_satisfaction: number
}
