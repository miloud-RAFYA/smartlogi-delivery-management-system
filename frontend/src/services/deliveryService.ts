
import api from './api'
import type {
  Delivery,
  DeliveryCreate,
  DeliveryUpdate,
} from '../types/business'

export const getDeliveries = async (): Promise<Delivery[]> => {
  const response = await api.get<Delivery[]>('/deliveries/')
  return response.data
}

export const getDelivery = async (id: number): Promise<Delivery> => {
  const response = await api.get<Delivery>(`/deliveries/${id}`)
  return response.data
}

export const createDelivery = async (
  data: DeliveryCreate,
): Promise<Delivery> => {
  const response = await api.post<Delivery>('/deliveries/', data)
  return response.data
}

export const updateDelivery = async (
  id: number,
  data: DeliveryUpdate,
): Promise<Delivery> => {
  const response = await api.put<Delivery>(`/deliveries/${id}`, data)
  return response.data
}

export const deleteDelivery = async (id: number): Promise<void> => {
  await api.delete(`/deliveries/${id}`)
}
