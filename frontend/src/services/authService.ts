import api from './api'
import type {
  ClientRegistration,
  LoginCredentials,
  TokenResponse,
  User,
} from '../types/auth'

export const login = async (
  credentials: LoginCredentials,
): Promise<TokenResponse> => {
  const formData = new URLSearchParams()

  formData.append('username', credentials.username)
  formData.append('password', credentials.password)

  const response = await api.post<TokenResponse>(
    '/auth/login',
    formData,
    {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    },
  )

  localStorage.setItem('access_token', response.data.access_token)

  return response.data
}

export const register = async (
  data: ClientRegistration,
): Promise<User> => {
  const response = await api.post<User>('/auth/register', data)
  return response.data
}

export const getCurrentUser = async (): Promise<User> => {
  const response = await api.get<User>('/auth/me')
  return response.data
}

export const logout = (): void => {
  localStorage.removeItem('access_token')
}