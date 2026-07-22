import { useState, useEffect } from 'react'
import { Sidebar } from '../components/Sidebar'
import { ChatInterface } from '../components/ChatInterface'
import { useAppStore } from '../store/useAppStore'
import { messageService, sessionService } from '../api/services'
import { Session, Message } from '../types'

export function Chat() {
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
    try {
      setLoading(true)
      const res = await sessionService.getAll()
      setSessions(res.data)
      if (res.data.length > 0) {
        setCurrentSession(res.data[0])
      }
    } catch (error) {
      console.error('Failed to load sessions:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleNewSession = async () => {
    try {
      const res = await sessionService.create({
        title: `Chat ${new Date().toLocaleString()}`,
        messages: []
      })
      addSession(res.data)
      setCurrentSession(res.data)
    } catch (error) {
      console.error('Failed to create session:', error)
    }
  }

  const handleSelectSession = async (id: string) => {
    try {
      setLoading(true)
      const res = await sessionService.getOne(id)
      setCurrentSession(res.data)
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
      const newUserMessage: Message = {
        id: Date.now().toString(),
        content,
        role: 'user',
        timestamp: new Date().toISOString()
      }
      addMessage(newUserMessage)

      const res = await messageService.send(currentSession.id, content)
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: res.data.message,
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
