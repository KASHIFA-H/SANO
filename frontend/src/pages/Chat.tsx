import { useState, useEffect } from 'react'
import { Sidebar } from '../components/Sidebar'
import { ChatInterface } from '../components/ChatInterface'
import { useAppStore } from '../store/useAppStore'
import { messageService, sessionService } from '../api/services'
import { Session, Message } from '../types'
import { useAuth } from '../context/AuthContext'

export function Chat() {
  const { user } = useAuth()
  const {
    sessions,
    currentSession,
    loading,
    setSessions,
    setCurrentSession,
    addSession,
    removeSession,
    addMessage,
    setLoading,
  } = useAppStore()

  useEffect(() => {
    loadSessions()
  }, [])

  const loadSessions = async () => {
    if (!user) return
    try {
      setLoading(true)
      const res = await sessionService.getAll(user.id)
      const sessionData = res.data.data?.items || res.data || []
      setSessions(sessionData)
      if (sessionData.length > 0) {
        handleSelectSession(sessionData[0].id)
      }
    } catch (error) {
      console.error('Failed to load sessions:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleNewSession = async () => {
    if (!user) return
    try {
      const res = await sessionService.create({
        channel: 'web',
        customer_id: user.id
      })
      const sessionData = res.data.data || res.data
      const fullSession = { ...sessionData, messages: [] }
      addSession(fullSession)
      setCurrentSession(fullSession)
    } catch (error) {
      console.error('Failed to create session:', error)
    }
  }

  const handleSelectSession = async (id: string) => {
    try {
      setLoading(true)
      const res = await sessionService.getOne(id)
      const sessionData = res.data.data || res.data
      
      const historyRes = await messageService.getHistory(id)
      const messagesData = historyRes.data.data?.items || historyRes.data || []
      const formattedMessages = messagesData.map((msg: any) => ({
        id: msg.id,
        content: msg.content,
        role: msg.sender === 'customer' ? 'user' : 'assistant',
        timestamp: msg.sent_at || msg.created_at
      }))

      setCurrentSession({ ...sessionData, messages: formattedMessages })
    } catch (error) {
      console.error('Failed to load session:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteSession = async (id: string) => {
    try {
      await sessionService.delete(id)
      removeSession(id)
      if (currentSession?.id === id) {
        const remaining = sessions.filter(s => s.id !== id)
        setCurrentSession(remaining[0] || null)
      }
    } catch (error) {
      console.error('Failed to delete session:', error)
    }
  }

  const handleSendMessage = async (content: string) => {
    if (!currentSession) return

    try {
      setLoading(true)
      // Display user message instantly
      const newUserMessage: Message = {
        id: Date.now().toString(),
        content,
        role: 'user',
        timestamp: new Date().toISOString()
      }
      addMessage(newUserMessage)

      // 1. Save user message to database
      await messageService.send(currentSession.id, content, 'customer')

      // 2. Get AI response from SANO backend
      const botRes = await messageService.getBotResponse(currentSession.id, content)
      const aiText = botRes.data?.response || 'I apologize, I had trouble understanding that.'

      // 3. Save AI response to database
      await messageService.send(currentSession.id, aiText, 'system')

      // 4. Display AI message
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: aiText,
        role: 'assistant',
        timestamp: new Date().toISOString()
      }
      addMessage(assistantMessage)
    } catch (error) {
      console.error('Failed to send message:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar
        sessions={sessions}
        activeSessionId={currentSession?.id || null}
        onNewSession={handleNewSession}
        onSelectSession={handleSelectSession}
        onDeleteSession={handleDeleteSession}
      />
      <div className="flex-1 flex flex-col p-6">
        {currentSession ? (
          <ChatInterface
            messages={currentSession.messages}
            loading={loading}
            onSendMessage={handleSendMessage}
          />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-400">
            <div className="text-center">
              <p className="text-xl mb-4">No session selected</p>
              <button onClick={handleNewSession} className="btn-burgundy">
                Create New Chat
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
