import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isAuthenticated = computed(() => !!token.value)

  function setAuth(newToken: string, newUser: any) {
    token.value = newToken
    user.value = newUser
    localStorage.setItem('token', newToken)
    localStorage.setItem('user', JSON.stringify(newUser))
    api.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    delete api.defaults.headers.common['Authorization']
  }

  async function login(username: string, password: string) {
    const res = await api.post('/api/auth/login', { username, password })
    setAuth(res.data.access_token, res.data.user)
    return res.data
  }

  async function register(data: { username: string; email: string; password: string; full_name?: string }) {
    const res = await api.post('/api/auth/register', data)
    setAuth(res.data.access_token, res.data.user)
    return res.data
  }

  async function fetchCurrentUser() {
    if (!token.value) return null
    api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
    const res = await api.get('/api/auth/me')
    user.value = res.data
    localStorage.setItem('user', JSON.stringify(res.data))
    return res.data
  }

  return { token, user, isAuthenticated, setAuth, logout, login, register, fetchCurrentUser }
})
