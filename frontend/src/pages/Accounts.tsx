import { useAuth } from '../context/AuthContext'
import { Link } from 'react-router-dom'
import { User, Settings, Shield, Bell, Check, Globe } from 'lucide-react'
import { useState } from 'react'

export function Accounts() {
  const { user, logout } = useAuth()
  
  const [password, setPassword] = useState('')
  const [showPasswordSuccess, setShowPasswordSuccess] = useState(false)
  const [twoFactor, setTwoFactor] = useState(true)
  const [emailAlerts, setEmailAlerts] = useState(true)
  const [pushNotifications, setPushNotifications] = useState(false)
  const [language, setLanguage] = useState('english')
  const [theme, setTheme] = useState('system')

  const handlePasswordUpdate = (e: React.FormEvent) => {
    e.preventDefault()
    if(password) {
       setShowPasswordSuccess(true)
       setTimeout(() => setShowPasswordSuccess(false), 3000)
       setPassword('')
    }
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="card-glass p-8 text-center max-w-md w-full rounded-2xl">
          <p className="text-gray-600 mb-4">Please log in to view your account settings.</p>
          <Link to="/login" className="btn-burgundy inline-block">Sign In</Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto space-y-8">
        
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Account Settings</h1>
          <p className="text-gray-600 mt-2">Manage your account details and preferences.</p>
        </div>

        {/* Profile Card */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
          <div className="px-6 py-8 sm:p-10">
            <div className="flex items-center space-x-6">
              <div className="w-24 h-24 bg-burgundy-100 rounded-full flex items-center justify-center flex-shrink-0 text-burgundy-600 shadow-inner">
                <User className="w-10 h-10" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">{user.email.split('@')[0]}</h2>
                <p className="text-gray-500 mt-1">{user.email}</p>
                <div className="mt-4 flex space-x-3">
                  <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    Active Plan
                  </span>
                </div>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-50 px-6 py-4 border-t border-gray-100 sm:px-10 flex justify-between items-center">
            <p className="text-sm text-gray-500">Member since {new Date().toLocaleDateString()}</p>
            <button onClick={logout} className="text-red-600 hover:text-red-700 font-medium text-sm transition-smooth">
              Sign Out
            </button>
          </div>
        </div>

        {/* Settings Options */}
        <div className="space-y-6">
           
           {/* Security Settings */}
           <div className="bg-white p-6 sm:p-8 rounded-2xl shadow-sm border border-gray-100">
             <div className="flex items-center space-x-3 mb-6 pb-4 border-b border-gray-100">
               <div className="p-2 bg-blue-50 text-blue-600 rounded-lg">
                 <Shield className="w-5 h-5" />
               </div>
               <h3 className="font-semibold text-lg text-gray-900">Security</h3>
             </div>
             
             <div className="space-y-6">
               <form onSubmit={handlePasswordUpdate}>
                 <label className="block text-sm font-medium text-gray-700 mb-2">Change Password</label>
                 <div className="flex space-x-3">
                   <input 
                     type="password" 
                     value={password}
                     onChange={(e) => setPassword(e.target.value)}
                     className="flex-1 px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:border-burgundy-600 focus:ring-1 focus:ring-burgundy-600 transition-smooth"
                     placeholder="New password"
                   />
                   <button type="submit" className="btn-burgundy px-6 py-2">Update</button>
                 </div>
                 {showPasswordSuccess && <p className="text-green-600 text-sm mt-2 flex items-center"><Check className="w-4 h-4 mr-1"/> Password updated successfully</p>}
               </form>
               
               <div className="flex items-center justify-between pt-4 border-t border-gray-50">
                 <div>
                   <p className="font-medium text-gray-900">Two-Factor Authentication (2FA)</p>
                   <p className="text-sm text-gray-500">Add an extra layer of security to your account.</p>
                 </div>
                 <button 
                   onClick={() => setTwoFactor(!twoFactor)}
                   className={`w-12 h-6 rounded-full transition-colors relative flex items-center cursor-pointer ${twoFactor ? 'bg-burgundy-600' : 'bg-gray-200'}`}
                 >
                   <div className={`w-4 h-4 bg-white rounded-full shadow transition-transform transform ${twoFactor ? 'translate-x-7' : 'translate-x-1'}`}></div>
                 </button>
               </div>
             </div>
           </div>
           
           {/* Notifications Settings */}
           <div className="bg-white p-6 sm:p-8 rounded-2xl shadow-sm border border-gray-100">
             <div className="flex items-center space-x-3 mb-6 pb-4 border-b border-gray-100">
               <div className="p-2 bg-purple-50 text-purple-600 rounded-lg">
                 <Bell className="w-5 h-5" />
               </div>
               <h3 className="font-semibold text-lg text-gray-900">Notifications</h3>
             </div>
             
             <div className="space-y-4">
               <div className="flex items-center justify-between">
                 <div>
                   <p className="font-medium text-gray-900">Email Alerts</p>
                   <p className="text-sm text-gray-500">Receive weekly summaries and important updates.</p>
                 </div>
                 <button 
                   onClick={() => setEmailAlerts(!emailAlerts)}
                   className={`w-12 h-6 rounded-full transition-colors relative flex items-center cursor-pointer ${emailAlerts ? 'bg-burgundy-600' : 'bg-gray-200'}`}
                 >
                   <div className={`w-4 h-4 bg-white rounded-full shadow transition-transform transform ${emailAlerts ? 'translate-x-7' : 'translate-x-1'}`}></div>
                 </button>
               </div>
               
               <div className="flex items-center justify-between pt-4 border-t border-gray-50">
                 <div>
                   <p className="font-medium text-gray-900">Push Notifications</p>
                   <p className="text-sm text-gray-500">Get notified instantly about new messages.</p>
                 </div>
                 <button 
                   onClick={() => setPushNotifications(!pushNotifications)}
                   className={`w-12 h-6 rounded-full transition-colors relative flex items-center cursor-pointer ${pushNotifications ? 'bg-burgundy-600' : 'bg-gray-200'}`}
                 >
                   <div className={`w-4 h-4 bg-white rounded-full shadow transition-transform transform ${pushNotifications ? 'translate-x-7' : 'translate-x-1'}`}></div>
                 </button>
               </div>
             </div>
           </div>
           
           {/* Preferences Settings */}
           <div className="bg-white p-6 sm:p-8 rounded-2xl shadow-sm border border-gray-100">
             <div className="flex items-center space-x-3 mb-6 pb-4 border-b border-gray-100">
               <div className="p-2 bg-burgundy-50 text-burgundy-600 rounded-lg">
                 <Settings className="w-5 h-5" />
               </div>
               <h3 className="font-semibold text-lg text-gray-900">Preferences</h3>
             </div>
             
             <div className="grid sm:grid-cols-2 gap-6">
               <div>
                 <label className="block text-sm font-medium text-gray-700 mb-2">Language</label>
                 <select 
                   value={language}
                   onChange={(e) => setLanguage(e.target.value)}
                   className="w-full px-4 py-2 border border-gray-200 rounded-lg cursor-pointer focus:outline-none focus:border-burgundy-600 focus:ring-1 focus:ring-burgundy-600 transition-smooth"
                 >
                   <option value="english">English</option>
                   <option value="spanish">Spanish</option>
                   <option value="french">French</option>
                   <option value="german">German</option>
                 </select>
               </div>
               
               <div>
                 <label className="block text-sm font-medium text-gray-700 mb-2">Theme</label>
                 <select 
                   value={theme}
                   onChange={(e) => setTheme(e.target.value)}
                   className="w-full px-4 py-2 border border-gray-200 rounded-lg cursor-pointer focus:outline-none focus:border-burgundy-600 focus:ring-1 focus:ring-burgundy-600 transition-smooth"
                 >
                   <option value="system">System Default</option>
                   <option value="light">Light Mode</option>
                   <option value="dark">Dark Mode</option>
                 </select>
               </div>
             </div>
           </div>
           
           {/* Admin Perks / System Configuration */}
           <div className="bg-gradient-to-r from-burgundy-900 to-burgundy-800 p-6 sm:p-8 rounded-2xl shadow-lg border border-burgundy-700 text-white">
             <div className="flex items-center space-x-3 mb-6 pb-4 border-b border-burgundy-700">
               <div className="p-2 bg-burgundy-700 text-white rounded-lg">
                 <Shield className="w-5 h-5" />
               </div>
               <h3 className="font-semibold text-lg">Admin Perks & Configuration</h3>
             </div>
             
             <div className="space-y-4 text-burgundy-100">
               <p className="text-sm">As a SANO Administrator, you have exclusive access to these system-wide perks and operations:</p>
               
               <div className="grid sm:grid-cols-2 gap-4 mt-4">
                 <div className="bg-burgundy-800/50 p-4 rounded-xl border border-burgundy-700">
                   <h4 className="font-medium text-white mb-1 flex items-center"><User className="w-4 h-4 mr-2" /> User Management</h4>
                   <p className="text-xs">Create, suspend, or promote Agent and Manager accounts across the platform.</p>
                 </div>
                 <div className="bg-burgundy-800/50 p-4 rounded-xl border border-burgundy-700">
                   <h4 className="font-medium text-white mb-1 flex items-center"><Globe className="w-4 h-4 mr-2" /> Global API Access</h4>
                   <p className="text-xs">Unrestricted rate limits for data ingestion and real-time behavioral event streaming.</p>
                 </div>
                 <div className="bg-burgundy-800/50 p-4 rounded-xl border border-burgundy-700">
                   <h4 className="font-medium text-white mb-1 flex items-center"><Settings className="w-4 h-4 mr-2" /> LLM Configuration</h4>
                   <p className="text-xs">Hot-swap AI models (GPT-4 / Claude) and tweak temperature/system prompts live.</p>
                 </div>
               </div>
               
               <div className="mt-6 pt-4 border-t border-burgundy-700 flex justify-end">
                 <button className="bg-white text-burgundy-900 px-6 py-2 rounded-lg font-medium hover:bg-gray-100 transition-smooth text-sm">
                   Open Admin Portal (Coming Soon)
                 </button>
               </div>
             </div>
           </div>
           
        </div>

      </div>
    </div>
  )
}
