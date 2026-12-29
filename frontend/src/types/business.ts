
export interface Client {
  id: number
  last_name: string
  first_name: string
  phone: string
  email: string | null
  address: string | null
  created_at: string
}

export interface ClientCreate {
  last_name: string
  first_name: string
  phone: string
  email: string | null
  address: string | null
}

export interface ClientUpdate {
  last_name?: string | null
  first_name?: string | null
  phone?: string | null
  email?: string | null
  address?: string | null
}

export interface Recipient {
  id: number
  client_id: number
  last_name: string
  first_name: string
  phone: string
  address: string
  city: string
  created_at: string
}

export interface RecipientCreate {
  client_id: number
  last_name: string
  first_name: string
  phone: string
  address: string
  city: string
}

export interface RecipientUpdate {
  client_id?: number | null
  last_name?: string | null
  first_name?: string | null
  phone?: string | null
  address?: string | null
  city?: string | null
}

export interface Delivery {
  id: number
  last_name: string
  first_name: string
  email: string
  vehicle: string
  zone_id: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface DeliveryCreate {
  last_name: string
  first_name: string
  email: string
  vehicle: string
  zone_id: number
  is_active: boolean
}

export interface DeliveryUpdate {
  last_name?: string | null
  first_name?: string | null
  email?: string | null
  vehicle?: string | null
  zone_id?: number | null
  is_active?: boolean | null
}

export interface Zone {
  id: number
  name: string
  code: string
  city: string
  description: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ZoneCreate {
  name: string
  code: string
  city: string
  description: string | null
  is_active: boolean
}

export interface ZoneUpdate {
  name?: string | null
  code?: string | null
  city?: string | null
  description?: string | null
  is_active?: boolean | null
}

export interface Package {
  id: number
  tracking_number: string
  description: string | null
  weight: string
  status: string
  priority: string
  destination_city: string
  created_at: string
  delivery_proof: string | null
  client_id: number
  recipient_id: number
  zone_id: number
  delivery_id: number | null
}


export interface PackageCreate {
  tracking_number: string
  description: string | null
  weight: number | string
  status: string
  priority: string
  destination_city: string
  delivery_proof: string | null
  client_id: number
  recipient_id: number
  zone_id: number
  delivery_id: number | null
}

export interface PackageUpdate {
  tracking_number?: string | null
  description?: string | null
  weight?: number | string | null
  status?: string | null
  priority?: string | null
  destination_city?: string | null
  delivery_proof?: string | null
  client_id?: number | null
  recipient_id?: number | null
  zone_id?: number | null
  delivery_id?: number | null
}


export interface DeliveryHistory {
  id: number
  package_id: number
  status: string
  changed_at: string
  comment: string | null
}

export interface DeliveryHistoryCreate {
  package_id: number
  status: string
  comment: string | null
}

export interface DeliveryHistoryUpdate {
  package_id?: number | null
  status?: string | null
  comment?: string | null
}

export interface ChatMessageRequest {
  question: string
  tracking_number?: string | null
}

export interface ChatMessageResponse {
  answer: string
}

export interface ChatbotMessageHistory {
  id: number
  role: string
  content: string
  created_at: string
}

export interface ChatbotConversation {
  id: number
  user_id: number | null
  title: string | null
  created_at: string
  messages: ChatbotMessageHistory[]
}
