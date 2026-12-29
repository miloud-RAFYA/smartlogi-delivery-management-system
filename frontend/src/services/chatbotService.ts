
import api from './api'
import type {
  ChatMessageRequest,
  ChatMessageResponse,
  ChatbotConversation,
} from '../types/business'

export const sendChatMessage = async (
  data: ChatMessageRequest,
): Promise<ChatMessageResponse> => {
  const response = await api.post<ChatMessageResponse>(
    '/chatbot/messages',
    data,
  )
  return response.data
}

export const getChatbotConversations = async (): Promise<
  ChatbotConversation[]
> => {
  const response = await api.get<ChatbotConversation[]>(
    '/chatbot/conversations',
  )
  return response.data
}
