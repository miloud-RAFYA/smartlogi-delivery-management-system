import api from './api'
import type {
  Client,
  ClientCreate,
  ClientUpdate,
} from '../types/business'

export const getClients = async (): Promise<Client[]> => {
  const response = await api.get<Client[]>('/clients/')
  return response.data
}

export const getClient = async (id: number): Promise<Client> => {
  const response = await api.get<Client>(`/clients/${id}`)
  return response.data
}

export const createClient = async (
  data: ClientCreate,
): Promise<Client> => {
  const response = await api.post<Client>('/clients/', data)
  return response.data
}

export const updateClient = async (
  id: number,
  data: ClientUpdate,
): Promise<Client> => {
  const response = await api.put<Client>(`/clients/${id}`, data)
  return response.data
}

export const deleteClient = async (id: number): Promise<void> => {
  await api.delete(`/clients/${id}`)
}