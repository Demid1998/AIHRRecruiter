import axios from 'axios'

const API_BASE_URL = '/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export interface LoginCredentials {
  email: string
  password: string
}

export interface User {
  id: number
  email: string
  name: string
  role: string
}

export interface Candidate {
  id: number
  name?: string
  telegram_id?: string
  email?: string
  role_applied?: string
  status: string
  meeting_datetime?: string
  created_at: string
  resume_url?: string
  interview_json?: any
  parsed_resume?: any
  ai_report?: any
}

export const authAPI = {
  login: async (credentials: LoginCredentials) => {
    const response = await api.post('/auth/login', credentials)
    return response.data
  },
  register: async (data: { email: string; password: string; name: string; role: string }) => {
    const response = await api.post('/auth/register', data)
    return response.data
  },
}

export const candidatesAPI = {
  getList: async (params?: { status?: string; role?: string }) => {
    const response = await api.get<Candidate[]>('/candidates', { params })
    return response.data
  },
  getDetail: async (id: number) => {
    const response = await api.get<Candidate>(`/candidates/${id}`)
    return response.data
  },
  invite: async (id: number, data: { meeting_datetime: string; duration_min: number; calendar_user_id: number }) => {
    const response = await api.post(`/candidates/${id}/invite`, data)
    return response.data
  },
  reject: async (id: number, reason?: string) => {
    const response = await api.post(`/candidates/${id}/reject`, { reason })
    return response.data
  },
  updateStatus: async (id: number, status: string) => {
    const response = await api.patch(`/candidates/${id}/status`, { status })
    return response.data
  },
  askAI: async (id: number, question: string, askerId: number) => {
    const response = await api.post(`/candidates/${id}/ask_ai`, { question, asker_id: askerId })
    return response.data
  },
}

export default api
