
import api from './api'
import type {
  Zone,
  ZoneCreate,
  ZoneUpdate,
} from '../types/business'

export const getZones = async (): Promise<Zone[]> => {
  const response = await api.get<Zone[]>('/zones/')
  return response.data
}

export const getActiveZones = async (): Promise<Zone[]> => {
  const response = await api.get<Zone[]>('/zones/active')
  return response.data
}

export const getZone = async (id: number): Promise<Zone> => {
  const response = await api.get<Zone>(`/zones/${id}`)
  return response.data
}

export const getZoneByCode = async (code: string): Promise<Zone> => {
  const response = await api.get<Zone>(
    `/zones/code/${encodeURIComponent(code)}`,
  )
  return response.data
}

export const createZone = async (
  data: ZoneCreate,
): Promise<Zone> => {
  const response = await api.post<Zone>('/zones/', data)
  return response.data
}

export const updateZone = async (
  id: number,
  data: ZoneUpdate,
): Promise<Zone> => {
  const response = await api.put<Zone>(`/zones/${id}`, data)
  return response.data
}

export const deleteZone = async (id: number): Promise<void> => {
  await api.delete(`/zones/${id}`)
}
