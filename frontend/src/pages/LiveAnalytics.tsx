import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { Activity, Users, MousePointer2, AlertTriangle, MessageCircle, Clock } from 'lucide-react'

export function LiveAnalytics() {
  const { websiteId } = useParams()
  const [stats, setStats] = useState({
    visitors: 0,
    events: 0,
    idleAlerts: 0,
    rageClicks: 0,
    chatConversations: 0,
  })

  useEffect(() => {
    if (!websiteId) return
    
    // Connect to dashboard websocket
    const ws = new WebSocket(`ws://localhost:8000/api/v1/monitoring/dashboard/ws/${websiteId}`)
    
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        setStats(data)
      } catch (e) {
        console.error("Error parsing stats", e)
      }
    }
    
    return () => {
      ws.close()
    }
  }, [websiteId])

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 font-serif flex items-center gap-3">
          <Activity className="w-8 h-8 text-burgundy-600 animate-pulse" /> 
          Live Behavior Engine
        </h1>
        <p className="text-gray-500 mt-2">Monitoring stream for Website ID: <span className="font-mono text-burgundy-600 bg-burgundy-50 px-2 py-1 rounded">{websiteId}</span></p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-burgundy-100">
          <div className="flex items-center gap-3 mb-2">
            <Users className="w-5 h-5 text-blue-500" />
            <h3 className="font-medium text-gray-600">Active Visitors</h3>
          </div>
          <p className="text-4xl font-bold text-gray-900">{stats.visitors}</p>
        </div>
        
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-burgundy-100">
          <div className="flex items-center gap-3 mb-2">
            <MousePointer2 className="w-5 h-5 text-purple-500" />
            <h3 className="font-medium text-gray-600">Behavior Events / min</h3>
          </div>
          <p className="text-4xl font-bold text-gray-900">{stats.events}</p>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-burgundy-100">
          <div className="flex items-center gap-3 mb-2">
            <MessageCircle className="w-5 h-5 text-green-500" />
            <h3 className="font-medium text-gray-600">Active AI Sessions</h3>
          </div>
          <p className="text-4xl font-bold text-gray-900">{stats.chatConversations}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-red-100 bg-red-50/30">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-6 h-6 text-red-500" />
              <h3 className="font-bold text-red-900">Rage Clicks Detected</h3>
            </div>
            <span className="text-3xl font-bold text-red-600">{stats.rageClicks}</span>
          </div>
          <p className="text-sm text-red-600/80">
            Sano is automatically intercepting these events and offering proactive AI assistance.
          </p>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-yellow-100 bg-yellow-50/30">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <Clock className="w-6 h-6 text-yellow-500" />
              <h3 className="font-bold text-yellow-900">Inactivity / Hesitation</h3>
            </div>
            <span className="text-3xl font-bold text-yellow-600">{stats.idleAlerts}</span>
          </div>
          <p className="text-sm text-yellow-600/80">
            Users who are idling are being sent contextual nudge messages.
          </p>
        </div>
      </div>
    </div>
  )
}
