import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Server, Plus, Globe, Activity, CheckCircle, RefreshCcw, Code, Trash2, X } from 'lucide-react'
import apiClient from '../api/client'

export function Websites() {
  const [websites, setWebsites] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [showAdd, setShowAdd] = useState(false)
  const [newSite, setNewSite] = useState({ name: '', url: '' })
  const [showScriptModal, setShowScriptModal] = useState<any>(null)

  useEffect(() => {
    fetchWebsites()
  }, [])

  const fetchWebsites = async () => {
    try {
      const res = await apiClient.get('/api/v1/websites/')
      setWebsites(res.data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await apiClient.post('/api/v1/websites/', newSite)
      setShowAdd(false)
      setNewSite({ name: '', url: '' })
      fetchWebsites()
      setShowScriptModal(res.data)
    } catch (e) {
      console.error(e)
    }
  }

  const handleDisconnect = async (websiteId: str) => {
    if (!confirm("Are you sure you want to disconnect and delete this website?")) return;
    try {
      await apiClient.delete(`/api/v1/websites/${websiteId}`)
      fetchWebsites()
    } catch (e) {
      console.error(e)
    }
  }

  const getSnippet = (websiteId: str) => {
    return `<!-- SANO Chatbot Embed -->
<script src="/sano-widget.js"></script>
<script>
  window.SANOChatbot.init({
    websiteId: '${websiteId}',
    apiUrl: 'http://localhost:8000/api/v1',
    primaryColor: '#c41f6e',
    logoUrl: 'http://localhost:3000/sano-logo.png'
  });
</script>

<!-- Live Analytics Engine -->
<script>
  (function(window, document, websiteId) {
    let ws = new WebSocket(\`ws://localhost:8000/api/v1/monitoring/ws/\${websiteId}\`);
    ws.onopen = () => ws.send(JSON.stringify({ type: "page_view", path: window.location.pathname }));
    document.addEventListener("click", (e) => {
      if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: "click", x: e.clientX, y: e.clientY }));
    });
  })(window, document, "${websiteId}");
</script>`
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 font-serif">Connected Websites</h1>
          <p className="text-gray-500 mt-2">Manage your client properties and installations</p>
        </div>
        <button onClick={() => setShowAdd(!showAdd)} className="btn-burgundy flex items-center gap-2">
          <Plus className="w-5 h-5" />
          Add Website
        </button>
      </div>

      {showAdd && (
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-burgundy-100 mb-8">
          <h3 className="text-lg font-semibold mb-4">Register New Property</h3>
          <form onSubmit={handleRegister} className="flex gap-4">
            <input 
              type="text" 
              placeholder="Website Name (e.g. Nova Cart)" 
              className="flex-1 input-field"
              value={newSite.name}
              onChange={e => setNewSite({...newSite, name: e.target.value})}
              required
            />
            <input 
              type="url" 
              placeholder="URL (e.g. http://localhost:5174)" 
              className="flex-1 input-field"
              value={newSite.url}
              onChange={e => setNewSite({...newSite, url: e.target.value})}
              required
            />
            <button type="submit" className="btn-burgundy">Register</button>
          </form>
        </div>
      )}

      {loading ? (
        <div className="flex justify-center py-12"><RefreshCcw className="w-8 h-8 animate-spin text-burgundy-600" /></div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {websites.map(site => (
            <div key={site.id} className="bg-white rounded-2xl p-6 shadow-sm border border-burgundy-100 hover:shadow-md transition-all">
              <div className="flex justify-between items-start mb-4">
                <div className="p-3 bg-burgundy-50 rounded-xl">
                  <Globe className="w-6 h-6 text-burgundy-600" />
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${site.enabled ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                  {site.status}
                </span>
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-1">{site.name}</h3>
              <p className="text-sm text-gray-500 mb-4">{site.url}</p>
              
              <div className="bg-gray-50 rounded-lg p-3 mb-4 flex justify-between items-center">
                <div>
                  <p className="text-xs text-gray-500 mb-1">SDK Website ID</p>
                  <code className="text-sm text-burgundy-600 font-mono select-all block break-all">{site.website_id}</code>
                </div>
                <button 
                  onClick={() => setShowScriptModal(site)}
                  className="p-2 bg-white rounded border border-gray-200 hover:bg-gray-50 text-gray-600"
                  title="View JS Script"
                >
                  <Code className="w-4 h-4" />
                </button>
              </div>

              <div className="flex justify-between items-center mt-6 pt-4 border-t border-gray-100">
                <Link to={`/analytics/${site.website_id}`} className="text-burgundy-600 font-medium hover:text-burgundy-700 flex items-center gap-1 text-sm">
                  <Activity className="w-4 h-4" /> Live Analytics
                </Link>
                <button 
                  onClick={() => handleDisconnect(site.website_id)}
                  className="text-red-500 hover:text-red-700 flex items-center gap-1 text-sm font-medium"
                >
                  <Trash2 className="w-4 h-4" /> Disconnect
                </button>
              </div>
            </div>
          ))}
          {websites.length === 0 && (
            <div className="col-span-full text-center py-12 text-gray-500">
              No websites connected yet. Register one to get started!
            </div>
          )}
        </div>
      )}

      {/* Script Modal */}
      {showScriptModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-xl font-bold font-serif text-gray-900">Your Tracking Script</h3>
              <button onClick={() => setShowScriptModal(null)} className="text-gray-400 hover:text-gray-600">
                <X className="w-6 h-6" />
              </button>
            </div>
            
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
              <p className="text-sm text-green-800">
                <strong>Website Registered Successfully!</strong><br />
                Copy the code below and paste it directly into the <code>&lt;head&gt;</code> or <code>&lt;body&gt;</code> of your website's HTML to instantly connect it to Sano.
              </p>
            </div>

            <div className="bg-gray-900 rounded-xl p-4 overflow-x-auto">
              <pre className="text-sm text-gray-300 font-mono">
                {getSnippet(showScriptModal.website_id)}
              </pre>
            </div>

            <div className="mt-6 flex justify-end">
              <button 
                onClick={() => {
                  navigator.clipboard.writeText(getSnippet(showScriptModal.website_id));
                  alert("Script copied to clipboard!");
                }}
                className="btn-burgundy"
              >
                Copy to Clipboard
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
