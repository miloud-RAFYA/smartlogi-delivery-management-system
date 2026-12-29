import api from './api'
import type {
  Recipient,
  RecipientCreate,
  RecipientUpdate,
} from '../types/business'

export const getRecipients = async (): Promise<Recipient[]> => {
  const response = await api.get<Recipient[]>('/recipients/')
  return response.data
}

export const getRecipientsByClient = async (
  clientId: number,
): Promise<Recipient[]> => {
  const response = await api.get<Recipient[]>(
    `/recipients/client/${clientId}`,
  )
  return response.data
}

export const getRecipient = async (id: number): Promise<Recipient> => {
  const response = await api.get<Recipient>(`/recipients/${id}`)
  return response.data
}

export const createRecipient = async (
  data: RecipientCreate,
): Promise<Recipient> => {
  const response = await api.post<Recipient>('/recipients/', data)
  return response.data
}

export const updateRecipient = async (
  id: number,
  data: RecipientUpdate,
): Promise<Recipient> => {
  const response = await api.put<Recipient>(`/recipients/${id}`, data)
  return response.data
}

export const deleteRecipient = async (id: number): Promise<void> => {
  await api.delete(`/recipients/${id}`)
}