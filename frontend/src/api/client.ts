import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLoginEndpoint = error.config?.url?.includes('/auth/login')
    if (error.response?.status === 401 && !isLoginEndpoint) {
      // Only clear and redirect if there's no token (truly unauthenticated)
      // Don't redirect on every 401 — backend API errors can trigger this
      const token = localStorage.getItem('auth_token')
      if (!token) {
        window.location.href = '/login'
      } else {
        // Token exists but request failed — likely expired or endpoint-specific
        // Only redirect if it's the session list (core auth check)
        if (error.config?.url?.includes('/sessions/') || error.config?.url?.includes('/sessions?')) {
          localStorage.removeItem('auth_token')
          localStorage.removeItem('sano_user')
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(error)
  }
)

export default apiClient
