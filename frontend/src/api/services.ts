import apiClient from './client'
import { Session, Message, ChatResponse } from '../types'

export const sessionService = {
  getAll: () => apiClient.get<Session[]>('/api/v1/sessions'),
  getOne: (id: string) => apiClient.get<Session>(`/api/v1/sessions/${id}`),
  create: (data: Partial<Session>) => apiClient.post<Session>('/api/v1/sessions', data),
  delete: (id: string) => apiClient.delete(`/api/v1/sessions/${id}`),
}

export const authService = {
  signup: (data: any) => apiClient.post('/api/v1/auth/signup', data),
  login: (data: any) => apiClient.post('/api/v1/auth/login', data),
}

export const messageService = {
  send: (sessionId: string, content: string) =>
    apiClient.post<ChatResponse>(`/api/v1/sessions/${sessionId}/messages`, { content }),
  getHistory: (sessionId: string) =>
    apiClient.get<Message[]>(`/api/v1/sessions/${sessionId}/messages`),
}

export const healthService = {
  check: () => apiClient.get('/health'),
}
