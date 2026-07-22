import { useState, useEffect } from 'react'
import { Send, X, MessageCircle, Loader2 } from 'lucide-react'
import { messageService, sessionService } from '../api/services'

import { useAuth } from '../context/AuthContext'

interface Message {
  id: string
  content: string
  role: 'user' | 'assistant'
}

export function ChatWidget() {
  const { user } = useAuth()
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'Hey! How can I help you today?',
      role: 'assistant'
    }
  ])
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [input, setInput] = useState('')

  const handleSend = async () => {
    if (!input.trim() || loading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      content: input,
      role: 'user'
    }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      let currentSessionId = sessionId
      if (!currentSessionId) {
        const res = await sessionService.create({ title: 'Widget Chat' })
        currentSessionId = res.data.id
        setSessionId(currentSessionId)
      }

      const res = await messageService.send(currentSessionId!, input)
      const assistantMessage: Message = {
        id: Date.now().toString(),
        content: res.data.message,
        role: 'assistant'
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Failed to send message:', error)
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        content: 'I encountered an error connecting to my neural core. Please try again.',
        role: 'assistant'
      }])
    } finally {
      setLoading(false)
    }
  }

  if (!user) {
    return null
  }

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 w-14 h-14 bg-gradient-to-br from-burgundy-600 to-burgundy-700 text-white rounded-full shadow-burgundy-lg flex items-center justify-center hover:scale-110 transition-smooth z-40"
      >
        <MessageCircle className="w-6 h-6" />
      </button>
    )
  }

  return (
    <div className="fixed bottom-6 right-6 w-96 max-h-96 card-glass rounded-2xl shadow-burgundy-lg flex flex-col z-40 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-burgundy-600 to-burgundy-700 text-white px-6 py-4 flex items-center justify-between">
        <h3 className="font-semibold">SANO Assistant</h3>
        <button
          onClick={() => setIsOpen(false)}
          className="hover:bg-white/20 p-1 rounded transition-smooth"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-xs px-4 py-2 rounded-lg text-sm ${
                msg.role === 'user'
                  ? 'bg-burgundy-600 text-white rounded-br-none'
                  : 'bg-gray-100 text-gray-800 rounded-bl-none'
              }`}
            >
              {msg.content}
            </div>
          </div>
        ))}
      </div>

      {loading && (
        <div className="px-4 pb-2 flex justify-start">
           <div className="bg-gray-100 px-4 py-2 rounded-lg rounded-bl-none flex items-center space-x-2">
             <Loader2 className="w-4 h-4 text-burgundy-600 animate-spin" />
             <span className="text-sm text-gray-500">SANO is typing...</span>
           </div>
        </div>
      )}

      {/* Input */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Type a message..."
            className="flex-1 px-3 py-2 rounded-lg border-2 border-gray-200 focus:border-burgundy-600 focus:outline-none text-sm transition-smooth"
          />
          <button
            onClick={handleSend}
            className="bg-burgundy-600 text-white p-2 rounded-lg hover:bg-burgundy-700 transition-smooth"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  )
}
