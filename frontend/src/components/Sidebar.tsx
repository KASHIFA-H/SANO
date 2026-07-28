import { Plus, Trash2, MessageSquare, Settings } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Session } from '../types'

interface SidebarProps {
  sessions: Session[]
  activeSessionId: string | null
  onNewSession: () => void
  onSelectSession: (id: string) => void
  onDeleteSession: (id: string) => void
}

export function Sidebar({
  sessions,
  activeSessionId,
  onNewSession,
  onSelectSession,
  onDeleteSession,
}: SidebarProps) {
  return (
    <div className="w-64 bg-white border-r border-burgundy-200 p-4 flex flex-col h-screen">
      <button
        onClick={onNewSession}
        className="w-full btn-burgundy mb-4 flex items-center justify-center space-x-2"
      >
        <Plus className="w-5 h-5" />
        <span>New Chat</span>
      </button>

      <div className="flex-1 overflow-y-auto space-y-2">
        {sessions.map((session) => (
          <div
            key={session.id}
            className={`group p-3 rounded-lg cursor-pointer transition-smooth ${
              activeSessionId === session.id
                ? 'bg-burgundy-100 border-2 border-burgundy-600'
                : 'hover:bg-burgundy-50'
            }`}
            onClick={() => onSelectSession(session.id)}
          >
            <div className="flex items-start space-x-2">
              <MessageSquare className="w-4 h-4 text-burgundy-600 flex-shrink-0 mt-0.5" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-800 truncate">
                  {session.title}
                </p>
                <p className="text-xs text-gray-500">
                  {new Date(session.created_at).toLocaleDateString()}
                </p>
              </div>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  onDeleteSession(session.id)
                }}
                className="opacity-0 group-hover:opacity-100 transition-opacity"
              >
                <Trash2 className="w-4 h-4 text-red-500 hover:text-red-700" />
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      <div className="border-t border-burgundy-200 pt-4 mt-4">
        <Link to="/accounts" className="w-full flex items-center justify-center space-x-2 text-sm text-burgundy-600 hover:text-burgundy-700 font-medium">
          <Settings className="w-4 h-4" />
          <span>Settings</span>
        </Link>
      </div>
    </div>
  )
}
