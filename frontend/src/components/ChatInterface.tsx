import { Send, Loader } from 'lucide-react'
import { useState, useRef, useEffect } from 'react'
import { Message } from '../types'

interface ChatInterfaceProps {
  messages: Message[]
  loading: boolean
  onSendMessage: (content: string) => void
}

export function ChatInterface({ messages = [], loading, onSendMessage }: ChatInterfaceProps) {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (input.trim()) {
      onSendMessage(input)
      setInput('')
    }
  }

  return (
    <div className="flex flex-col h-full bg-gradient-to-b from-burgundy-50 to-white rounded-2xl overflow-hidden shadow-burgundy-lg relative">
      {/* Background Layer: High-tech AI background */}
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none opacity-25">
        <img src="/ai-bg.png" alt="AI Background" className="w-full h-full object-cover" />
      </div>

      {/* Background Layer: SANO Logo Watermark */}
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none opacity-[0.08]">
        <img src="/sano-logo.png" alt="SANO Watermark" className="w-2/3 max-w-md object-contain" />
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 relative z-10">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <div className="text-4xl mb-4">👋</div>
              <p className="text-gray-400">Start a conversation with SANO</p>
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs lg:max-w-md px-4 py-3 rounded-lg ${
                  msg.role === 'user'
                    ? 'bg-burgundy-600 text-white rounded-br-none'
                    : 'bg-white border-2 border-burgundy-200 text-gray-800 rounded-bl-none'
                }`}
              >
                {msg.content}
              </div>
            </div>
          ))
        )}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-white border-2 border-burgundy-200 px-4 py-3 rounded-lg rounded-bl-none">
              <Loader className="w-5 h-5 text-burgundy-600 animate-spin" />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-burgundy-200 p-4 bg-white">
        <form onSubmit={handleSubmit} className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            disabled={loading}
            className="flex-1 px-4 py-2.5 rounded-lg border-2 border-burgundy-200 focus:border-burgundy-600 focus:outline-none transition-smooth disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="btn-burgundy disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
      </div>
    </div>
  )
}
