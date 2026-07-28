/**
 * EmbeddableChatbot Component
 * This component can be embedded into any third-party website
 * It provides behavior monitoring and chatbot functionality
 */

import { useEffect, useState, useRef } from 'react';
import { MessageCircle, X, Send } from 'lucide-react';

interface EmbeddableChatbotProps {
  websiteId: string;
  apiUrl?: string;
  position?: 'bottom-right' | 'bottom-left';
  primaryColor?: string;
}

interface Message {
  id: string;
  type: 'bot' | 'user';
  content: string;
  timestamp: number;
}

interface BehaviorEvent {
  type: string;
  timestamp: number;
  data?: Record<string, any>;
}

/**
 * Main Embeddable Chatbot Component
 * Can be embedded into any website by including the SANO embed script
 */
export function EmbeddableChatbot({
  websiteId,
  apiUrl = 'http://localhost:8000/api/v1',
  position = 'bottom-right',
  primaryColor = '#2563eb',
}: EmbeddableChatbotProps) {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [inactivityTime, setInactivityTime] = useState(0);
  const [showInactivityPopup, setShowInactivityPopup] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inactivityTimerRef = useRef<NodeJS.Timeout | null>(null);
  const sessionIdRef = useRef(generateSessionId());

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Track user activity
  useEffect(() => {
    const handleActivity = () => {
      setInactivityTime(0);
      setShowInactivityPopup(false);

      // Log activity
      logBehaviorEvent({
        type: 'user_active',
        timestamp: Date.now(),
      });
    };

    // Listen for user interactions
    document.addEventListener('mousemove', handleActivity);
    document.addEventListener('keypress', handleActivity);
    document.addEventListener('scroll', handleActivity);
    document.addEventListener('click', handleActivity);

    return () => {
      document.removeEventListener('mousemove', handleActivity);
      document.removeEventListener('keypress', handleActivity);
      document.removeEventListener('scroll', handleActivity);
      document.removeEventListener('click', handleActivity);
    };
  }, []);

  // Monitor inactivity (2 minutes)
  useEffect(() => {
    if (inactivityTimerRef.current) {
      clearInterval(inactivityTimerRef.current);
    }

    inactivityTimerRef.current = setInterval(() => {
      setInactivityTime((prev) => prev + 1);

      // Show popup after 2 minutes (120 seconds)
      if (inactivityTime >= 119 && !showInactivityPopup) {
        setShowInactivityPopup(true);
        logBehaviorEvent({
          type: 'inactivity_detected',
          timestamp: Date.now(),
          data: { duration: 120 },
        });
      }
    }, 1000);

    return () => {
      if (inactivityTimerRef.current) {
        clearInterval(inactivityTimerRef.current);
      }
    };
  }, [inactivityTime, showInactivityPopup]);

  // Log behavior events to SANO backend
  const logBehaviorEvent = async (event: BehaviorEvent) => {
    try {
      await fetch(`${apiUrl}/analytics/events/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sessionId: sessionIdRef.current,
          websiteId,
          eventType: event.type,
          timestamp: event.timestamp,
          data: event.data,
        }),
      });
    } catch (error) {
      console.error('Failed to log event:', error);
    }
  };

  // Send message to chatbot
  const handleSendMessage = async () => {
    if (!input.trim()) return;

    // Add user message
    setMessages((prev) => [
      ...prev,
      {
        id: `user-${Date.now()}`,
        type: 'user',
        content: input,
        timestamp: Date.now(),
      },
    ]);

    const userMessage = input;
    setInput('');
    setIsLoading(true);

    try {
      // Get response from SANO backend
      const response = await fetch(`${apiUrl}/sano/chatbot-response/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          userMessage,
          context: {
            currentPage: window.location.pathname,
            websiteId,
            sessionId: sessionIdRef.current,
          },
        }),
      });

      const data = await response.json();

      // Add bot response
      setMessages((prev) => [
        ...prev,
        {
          id: `bot-${Date.now()}`,
          type: 'bot',
          content: data.response || 'I apologize, I had trouble understanding that.',
          timestamp: Date.now(),
        },
      ]);

      // Log message interaction
      logBehaviorEvent({
        type: 'chatbot_message',
        timestamp: Date.now(),
        data: { intent: data.intent },
      });
    } catch (error) {
      console.error('Error getting chatbot response:', error);
      setMessages((prev) => [
        ...prev,
        {
          id: `bot-${Date.now()}`,
          type: 'bot',
          content: 'Sorry, I had trouble connecting. Please try again.',
          timestamp: Date.now(),
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  // Inactivity Popup
  if (showInactivityPopup && !open) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
        <div
          className="bg-white rounded-lg shadow-xl max-w-sm w-full p-6 animate-in fade-in scale-95"
          style={{ borderTop: `4px solid ${primaryColor}` }}
        >
          <h3 className="text-lg font-semibold mb-2">Are you there?</h3>
          <p className="text-gray-600 mb-4">
            We noticed you haven't been active for a while. Do you need any help?
          </p>
          <div className="flex gap-2">
            <button
              onClick={() => {
                setOpen(true);
                setShowInactivityPopup(false);
                logBehaviorEvent({
                  type: 'help_requested',
                  timestamp: Date.now(),
                });
              }}
              className="flex-1 text-white px-4 py-2 rounded text-sm font-medium transition-colors"
              style={{ backgroundColor: primaryColor }}
            >
              Yes, Help Me
            </button>
            <button
              onClick={() => setShowInactivityPopup(false)}
              className="flex-1 border border-gray-300 hover:bg-gray-50 text-gray-700 px-4 py-2 rounded text-sm font-medium transition-colors"
            >
              I'm Fine
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Chat Bubble (when closed)
  if (!open) {
    return (
      <button
        onClick={() => {
          setOpen(true);
          logBehaviorEvent({
            type: 'chatbot_opened',
            timestamp: Date.now(),
          });
        }}
        className="fixed z-40 p-4 rounded-full shadow-lg hover:shadow-xl transition-all text-white"
        style={{
          backgroundColor: primaryColor,
          [position === 'bottom-right' ? 'right' : 'left']: '24px',
          bottom: '24px',
        }}
        aria-label="Open SANO Chatbot"
      >
        <MessageCircle size={24} />
      </button>
    );
  }

  // Chat Widget (when open)
  return (
    <div
      className="fixed w-96 max-w-[calc(100%-2rem)] bg-white rounded-lg shadow-xl border border-gray-200 flex flex-col max-h-[600px] z-50"
      style={{
        [position === 'bottom-right' ? 'right' : 'left']: '24px',
        bottom: '24px',
      }}
    >
      {/* Header */}
      <div className="text-white p-4 rounded-t-lg flex items-center justify-between" style={{ backgroundColor: primaryColor }}>
        <div>
          <h3 className="font-semibold">SANO Assistant</h3>
          <p className="text-xs opacity-90">Always here to help</p>
        </div>
        <button
          onClick={() => setOpen(false)}
          className="hover:bg-opacity-80 p-1 rounded transition-colors"
          aria-label="Close chatbot"
        >
          <X size={20} />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            <p className="text-sm">How can we help you today?</p>
          </div>
        )}
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs p-3 rounded-lg text-sm ${
                msg.type === 'user'
                  ? 'text-white rounded-br-none'
                  : 'bg-white text-gray-800 border border-gray-200 rounded-bl-none'
              }`}
              style={{
                backgroundColor: msg.type === 'user' ? primaryColor : undefined,
              }}
            >
              {msg.content}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 p-3 rounded-lg rounded-bl-none">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-200 p-3 bg-white rounded-b-lg flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
          placeholder="Type your question..."
          className="flex-1 border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2"
          style={{ focusRingColor: primaryColor }}
          disabled={isLoading}
        />
        <button
          onClick={handleSendMessage}
          disabled={isLoading || !input.trim()}
          className="text-white p-2 rounded transition-colors"
          style={{ backgroundColor: primaryColor }}
          aria-label="Send message"
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  );
}

// Generate unique session ID
function generateSessionId(): string {
  return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}
