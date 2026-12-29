
import api from './api'
import type {
  DeliveryHistory,
  DeliveryHistoryCreate,
  DeliveryHistoryUpdate,
} from '../types/business'

export const getDeliveryHistory = async (): Promise<DeliveryHistory[]> => {
  const response = await api.get<DeliveryHistory[]>('/delivery-history/')
  return response.data
}

export const getPackageHistory = async (
  packageId: number,
): Promise<DeliveryHistory[]> => {
  const response = await api.get<DeliveryHistory[]>(
    `/delivery-history/packages/${packageId}`,
  )
  return response.data
}

export const getHistoryRecord = async (
  id: number,
): Promise<DeliveryHistory> => {
  const response = await api.get<DeliveryHistory>(
    `/delivery-history/${id}`,
  )
  return response.data
}

export const createHistoryRecord = async (
  data: DeliveryHistoryCreate,
): Promise<DeliveryHistory> => {
  const response = await api.post<DeliveryHistory>(
    '/delivery-history/',
    data,
  )
  return response.data
}

export const updateHistoryRecord = async (
  id: number,
  data: DeliveryHistoryUpdate,
): Promise<DeliveryHistory> => {
  const response = await api.put<DeliveryHistory>(
    `/delivery-history/${id}`,
    data,
  )
  return response.data
}

export const deleteHistoryRecord = async (id: number): Promise<void> => {
  await api.delete(`/delivery-history/${id}`)
}
