import { LineChart, Users, MessageSquare, Clock } from 'lucide-react'

export function Dashboard() {
  const stats = [
    { label: 'Total Sessions', value: '1,248', icon: MessageSquare, color: 'burgundy' },
    { label: 'Active Users', value: '342', icon: Users, color: 'burgundy' },
    { label: 'Avg Response', value: '1.2s', icon: Clock, color: 'burgundy' },
    { label: 'Satisfaction', value: '9.8/10', icon: LineChart, color: 'burgundy' },
  ]

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Dashboard</h1>
          <p className="text-gray-600">Monitor your SANO performance and analytics</p>
        </div>

        {/* Stats Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {stats.map((stat, idx) => (
            <div key={idx} className="card-glass p-6 hover:shadow-burgundy transition-smooth">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-600 text-sm">{stat.label}</p>
                  <p className="text-3xl font-bold text-gray-900 mt-2">{stat.value}</p>
                </div>
                <stat.icon className="w-12 h-12 text-burgundy-600 opacity-20" />
              </div>
            </div>
          ))}
        </div>

        {/* Charts Section */}
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card-glass p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Conversation Trends</h2>
            <div className="h-64 bg-gradient-to-br from-burgundy-50 to-burgundy-100 rounded-lg flex flex-col items-center justify-end p-4 text-gray-400 relative overflow-hidden shadow-inner">
              <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
                <path d="M0,100 L0,80 C20,70 40,90 60,60 C80,30 90,40 100,20 L100,100 Z" fill="rgba(196, 31, 110, 0.2)" />
                <path d="M0,80 C20,70 40,90 60,60 C80,30 90,40 100,20" fill="none" stroke="#c41f6e" strokeWidth="2" />
              </svg>
            </div>
          </div>

          <div className="card-glass p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">User Satisfaction</h2>
            <div className="h-64 bg-gradient-to-br from-burgundy-50 to-burgundy-100 rounded-lg flex items-end justify-between p-6 text-gray-400 relative overflow-hidden shadow-inner">
               <div className="w-1/6 bg-burgundy-600 rounded-t-sm" style={{ height: '40%' }}></div>
               <div className="w-1/6 bg-burgundy-600 rounded-t-sm" style={{ height: '50%' }}></div>
               <div className="w-1/6 bg-burgundy-600 rounded-t-sm" style={{ height: '70%' }}></div>
               <div className="w-1/6 bg-burgundy-600 rounded-t-sm" style={{ height: '60%' }}></div>
               <div className="w-1/6 bg-burgundy-600 rounded-t-sm" style={{ height: '90%' }}></div>
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="mt-8 card-glass p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Recent Activity</h2>
          <div className="space-y-3">
            {[
              { id: 1, action: 'User initiated chat', time: 'Just now', color: 'bg-green-500' },
              { id: 2, action: 'AI resolved inquiry', time: '2 mins ago', color: 'bg-burgundy-600' },
              { id: 3, action: 'New account registered', time: '15 mins ago', color: 'bg-blue-500' },
              { id: 4, action: 'Agent escalated issue', time: '1 hour ago', color: 'bg-orange-500' },
              { id: 5, action: 'System health check passed', time: '2 hours ago', color: 'bg-gray-500' },
            ].map((activity) => (
              <div key={activity.id} className="flex items-center justify-between p-3 bg-burgundy-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">{activity.action}</p>
                  <p className="text-sm text-gray-600">{activity.time}</p>
                </div>
                <div className={`w-2 h-2 ${activity.color} rounded-full`}></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
