import { useState, useEffect, useRef } from 'react';
import { Send, X, MessageCircle, Loader2 } from 'lucide-react';
import { messageService, sessionService } from '../api/services';
import apiClient from '../api/client';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
}

export function SanoWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'Hey! How can I help you today?',
      role: 'assistant'
    }
  ]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    const handleContext = (e: any) => {
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        content: e.detail.message || e.detail,
        role: 'assistant'
      }]);
      setIsOpen(true);
    };

    window.addEventListener('sano:update_context', handleContext as any);
    window.addEventListener('sano:trigger_chat', handleContext as any);
    return () => {
      window.removeEventListener('sano:update_context', handleContext as any);
      window.removeEventListener('sano:trigger_chat', handleContext as any);
    };
  }, []);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: input,
      role: 'user'
    };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const res = await apiClient.post('/api/v1/sano/chatbot-response/', {
        userMessage: input,
        sessionId: sessionId || Date.now().toString(),
        userId: 'guest'
      });
      
      const assistantMessage: Message = {
        id: Date.now().toString(),
        content: res.data.response,
        role: 'assistant'
      };
      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Failed to send message:', error);
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        content: 'I encountered an error connecting to my neural core. Please try again.',
        role: 'assistant'
      }]);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 w-20 h-20 rounded-full shadow-lg flex items-center justify-center hover:scale-110 transition-all duration-300 z-[9999]"
        style={{ background: 'white', color: '#c41f6e', border: '2px solid #fce7f3' }}
      >
        <img src="/sano-logo.png" alt="Sano Logo" className="w-14 h-14 object-contain drop-shadow-md" onError={(e) => { e.currentTarget.style.display = 'none'; e.currentTarget.nextElementSibling!.classList.remove('hidden'); }} />
        <MessageCircle className="w-8 h-8 hidden" />
      </button>
    );
  }

  return (
    <div className="fixed bottom-6 right-6 w-96 max-h-[500px] h-[70vh] bg-white/90 backdrop-blur-md rounded-2xl shadow-2xl flex flex-col z-[9999] overflow-hidden" style={{ fontFamily: '"Times New Roman", Times, serif' }}>
      {/* Header */}
      <div className="px-6 py-4 flex items-center justify-between shadow-md" style={{ background: 'white', color: '#c41f6e', borderBottom: '1px solid #fce7f3' }}>
        <div className="flex items-center gap-3">
           <div className="relative">
             <img src="/sano-logo.png" alt="Sano" className="w-12 h-12 object-contain drop-shadow-md" onError={(e) => { e.currentTarget.style.display = 'none'; }} />
             <div className="absolute -bottom-1 -right-1 w-2.5 h-2.5 rounded-full bg-green-400 border-2 border-[#c41f6e] animate-pulse"></div>
           </div>
           <h3 className="font-semibold text-lg font-sans tracking-wide">SANO Assistant</h3>
        </div>
        <button
          onClick={() => setIsOpen(false)}
          className="hover:bg-white/20 p-1.5 rounded transition-all"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-white/90">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[80%] px-4 py-2.5 text-sm shadow-sm ${
                msg.role === 'user' ? 'rounded-2xl rounded-br-sm' : 'rounded-2xl rounded-bl-sm'
              }`}
              style={{
                background: msg.role === 'user' ? 'linear-gradient(to right, #c41f6e, #a01555)' : 'white',
                color: msg.role === 'user' ? 'white' : '#1f2937',
                border: msg.role === 'user' ? 'none' : '1px solid #f3f4f6'
              }}
            >
              {msg.content}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {loading && (
        <div className="px-4 py-2 bg-white flex justify-start">
           <div className="bg-white border border-gray-100 px-4 py-2.5 rounded-2xl rounded-bl-sm flex items-center space-x-2 shadow-sm" style={{ border: '1px solid #f3f4f6' }}>
             <Loader2 className="w-4 h-4 animate-spin" style={{ color: '#c41f6e' }} />
             <span className="text-sm font-medium" style={{ color: '#6b7280' }}>SANO is typing...</span>
           </div>
        </div>
      )}

      {/* Input */}
      <div className="border-t border-gray-100 p-4 bg-white">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Type your message..."
            className="flex-1 px-4 py-2.5 rounded-xl border border-gray-200 focus:border-[#c41f6e] focus:ring-1 focus:ring-[#c41f6e] focus:outline-none text-sm transition-all text-black"
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="p-2.5 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            style={{ background: '#c41f6e', color: 'white' }}
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
}
