export interface LoginCredentials {
  username: string
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
}

export type UserRole = 'MANAGER' | 'DELIVERY' | 'CLIENT'

export interface User {
  id: number
  email: string
  role: UserRole
  created_at: string
  client_id: number | null
  delivery_id: number | null
}

export interface ClientRegistration {
  email: string
  password: string
  first_name: string
  last_name: string
  phone: string
  address: string | null
}