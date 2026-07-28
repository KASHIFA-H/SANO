import apiClient from './client'
import { Session, Message, ChatResponse } from '../types'

export const sessionService = {
  getAll: (userId?: string) => apiClient.get<Session[]>(`/api/v1/sessions/${userId ? `?userId=${userId}` : ''}`),
  getOne: (id: string) => apiClient.get<Session>(`/api/v1/sessions/${id}/`),
  create: (data: Partial<Session> & { user_id?: string }) => apiClient.post<Session>('/api/v1/sessions/', data),
  delete: (id: string) => apiClient.delete(`/api/v1/sessions/${id}/`),
}

export const authService = {
  signup: (data: any) => apiClient.post('/api/v1/auth/signup', data),
  login: (data: any) => apiClient.post('/api/v1/auth/login', data),
}

export const messageService = {
  send: (sessionId: string, content: string, sender: string = 'agent') =>
    apiClient.post<ChatResponse>(`/api/v1/sessions/${sessionId}/messages`, { content, sender }),
  getHistory: (sessionId: string) =>
    apiClient.get<Message[]>(`/api/v1/sessions/${sessionId}/messages`),
  getBotResponse: (sessionId: string, content: string) =>
    apiClient.post(`/api/v1/sano/chatbot-response/`, { userMessage: content, context: { sessionId } }),
}

export const healthService = {
  check: () => apiClient.get('/health'),
}

export const analyticsService = {
  getStats: () => apiClient.get('/api/v1/analytics'),
}
