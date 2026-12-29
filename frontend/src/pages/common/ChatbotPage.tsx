
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Bot, Send, User, LoaderCircle, Package } from 'lucide-react'
import { isAxiosError } from 'axios'

import { useAuth } from '../../contexts/AuthContext'
import { sendChatMessage } from '../../services/chatbotService'

interface Message {
  id: number
  role: 'assistant' | 'user'
  content: string
  createdAt: Date
}

const ChatbotPage = () => {
  const { user } = useAuth()

  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      role: 'assistant',
      content:
        'Bonjour ! Je suis l’assistant SmartLogi. Je peux vous aider concernant les colis, les livraisons et le fonctionnement du service. Comment puis-je vous aider ?',
      createdAt: new Date(),
    },
  ])

  const [question, setQuestion] = useState('')
  const [trackingNumber, setTrackingNumber] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const messagesEndRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isSending])

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const cleanQuestion = question.trim()
    const cleanTrackingNumber = trackingNumber.trim()

    if (cleanQuestion.length < 2 || cleanQuestion.length > 500) {
      setError('La question doit contenir entre 2 et 500 caractères.')
      return
    }

    if (cleanTrackingNumber.length > 50) {
      setError('Le numéro de suivi ne doit pas dépasser 50 caractères.')
      return
    }

    const userMessage: Message = {
      id: Date.now(),
      role: 'user',
      content: cleanQuestion,
      createdAt: new Date(),
    }

    setMessages((previous) => [...previous, userMessage])
    setQuestion('')
    setError(null)
    setIsSending(true)

    try {
      const response = await sendChatMessage({
        question: cleanQuestion,
        ...(cleanTrackingNumber
          ? { tracking_number: cleanTrackingNumber }
          : {}),
      })

      const assistantMessage: Message = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.answer,
        createdAt: new Date(),
      }

      setMessages((previous) => [...previous, assistantMessage])
      setTrackingNumber('')
    } catch (err: unknown) {
      let errorMessage =
        'Impossible de contacter le chatbot. Veuillez réessayer.'

      if (isAxiosError(err)) {
        const detail = err.response?.data?.detail

        if (typeof detail === 'string') {
          errorMessage = detail
        } else if (err.response?.status === 429) {
          errorMessage =
            'La limite de requêtes est atteinte. Veuillez patienter avant de réessayer.'
        }
      }

      setError(errorMessage)
    } finally {
      setIsSending(false)
    }
  }

  const roleLabel =
    user?.role === 'MANAGER'
      ? 'Gestionnaire'
      : user?.role === 'DELIVERY'
        ? 'Livreur'
        : 'Client'

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Assistant SmartLogi
        </h1>
        <p className="mt-1 text-sm text-gray-500">
          Posez vos questions concernant vos colis et les livraisons.
        </p>
      </div>

      <div className="flex h-[calc(100vh-220px)] min-h-[500px] flex-col overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
        <div className="flex items-center gap-3 border-b border-gray-200 px-5 py-4">
          <div className="flex h-11 w-11 items-center justify-center rounded-full bg-blue-100 text-blue-700">
            <Bot size={23} />
          </div>

          <div className="flex-1">
            <h2 className="font-semibold text-gray-900">
              SmartLogi AI
            </h2>
            <p className="text-xs text-gray-500">
              Assistant virtuel · {roleLabel}
            </p>
          </div>

          <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-700">
            Disponible
          </span>
        </div>

        <div className="flex-1 space-y-5 overflow-y-auto bg-gray-50 p-5">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex items-start gap-3 ${
                message.role === 'user' ? 'flex-row-reverse' : ''
              }`}
            >
              <div
                className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-blue-100 text-blue-700'
                }`}
              >
                {message.role === 'user' ? (
                  <User size={18} />
                ) : (
                  <Bot size={19} />
                )}
              </div>

              <div
                className={`max-w-[80%] rounded-xl px-4 py-3 shadow-sm ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'border border-gray-200 bg-white text-gray-800'
                }`}
              >
                <p className="whitespace-pre-wrap text-sm leading-6">
                  {message.content}
                </p>

                <p
                  className={`mt-2 text-right text-[10px] ${
                    message.role === 'user'
                      ? 'text-blue-100'
                      : 'text-gray-400'
                  }`}
                >
                  {message.createdAt.toLocaleTimeString('fr-FR', {
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </p>
              </div>
            </div>
          ))}

          {isSending && (
            <div className="flex items-start gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-100 text-blue-700">
                <Bot size={19} />
              </div>

              <div className="flex items-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm text-gray-500">
                <LoaderCircle size={16} className="animate-spin" />
                L'assistant prépare une réponse...
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {error && (
          <div className="border-t border-red-100 bg-red-50 px-5 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="space-y-3 border-t border-gray-200 bg-white p-4"
        >
          <div className="flex items-center gap-2 text-xs font-medium text-gray-600">
            <Package size={15} />
            Numéro de suivi (facultatif)
          </div>

          <input
            type="text"
            value={trackingNumber}
            onChange={(event) => setTrackingNumber(event.target.value)}
            maxLength={50}
            placeholder="Ex. : SL-2026-0001"
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
          />

          <div className="flex items-end gap-3">
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              maxLength={500}
              rows={2}
              placeholder="Écrivez votre question..."
              className="min-h-[48px] flex-1 resize-none rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />

            <button
              type="submit"
              disabled={isSending || question.trim().length < 2}
              className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-blue-600 text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
              aria-label="Envoyer le message"
            >
              {isSending ? (
                <LoaderCircle size={19} className="animate-spin" />
              ) : (
                <Send size={19} />
              )}
            </button>
          </div>

          <p className="text-right text-xs text-gray-400">
            {question.length}/500 caractères
          </p>
        </form>
      </div>
    </div>
  )
}

export default ChatbotPage
