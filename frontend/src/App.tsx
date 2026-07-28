import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Navbar } from './components/Navbar'
import { ChatWidget } from './components/ChatWidget'
import { Home } from './pages/Home'
import { Chat } from './pages/Chat'
import { Splash } from './pages/Splash'
import { Login } from './pages/Login'
import { Signup } from './pages/Signup'
import { Accounts } from './pages/Accounts'
import { Websites } from './pages/Websites'
import { LiveAnalytics } from './pages/LiveAnalytics'

import { Contact } from './pages/Contact'
import { About } from './pages/About'
import { Features } from './pages/Features'
import { Pricing, Security, Blog, Privacy, Terms } from './pages/PlaceholderPages'

import { useState, useEffect } from 'react'
import { Intro } from './pages/Intro'
import { AuthProvider } from './context/AuthContext'
import { ProtectedRoute } from './components/ProtectedRoute'

function App() {
  const [showSplash, setShowSplash] = useState(true)

  if (showSplash) {
    return <Intro onComplete={() => setShowSplash(false)} />
  }

  return (
    <AuthProvider>
      <Router>
        <div className="min-h-screen bg-gradient-to-br from-burgundy-50 via-white to-burgundy-50 relative overflow-hidden">
          
          {/* Global Floating Bubbles Background */}
          <div className="fixed inset-0 pointer-events-none z-0">
            {[...Array(12)].map((_, i) => (
              <div 
                key={`global-bubble-${i}`} 
                className="absolute animate-float-bubble rounded-full bg-white border border-burgundy-100"
                style={{
                  left: `${(i * 8.5) % 100}%`,
                  width: `${10 + Math.random() * 30}px`,
                  height: `${10 + Math.random() * 30}px`,
                  bottom: '-50px',
                  animationDuration: `${5 + Math.random() * 8}s`,
                  animationDelay: `${Math.random() * 5}s`
                }}
              ></div>
            ))}
          </div>

          <div className="relative z-10">
            <Navbar />
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/home" element={<Home />} />
              <Route path="/splash" element={<Splash />} />
              <Route path="/login" element={<Login />} />
              <Route path="/signup" element={<Signup />} />
              <Route path="/chat" element={<ProtectedRoute><Chat /></ProtectedRoute>} />
              <Route path="/accounts" element={<ProtectedRoute><Accounts /></ProtectedRoute>} />
              <Route path="/websites" element={<ProtectedRoute><Websites /></ProtectedRoute>} />
              <Route path="/analytics/:websiteId" element={<ProtectedRoute><LiveAnalytics /></ProtectedRoute>} />
              <Route path="/contact" element={<Contact />} />
              <Route path="/about" element={<About />} />
              <Route path="/features" element={<Features />} />
              <Route path="/pricing" element={<Pricing />} />
              <Route path="/security" element={<Security />} />
              <Route path="/blog" element={<Blog />} />
              <Route path="/privacy" element={<Privacy />} />
              <Route path="/terms" element={<Terms />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
            <ChatWidget />
          </div>
        </div>
      </Router>
    </AuthProvider>
  )
}

export default App
