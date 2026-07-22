import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Logo } from '../components/Logo'
import { Sparkles } from 'lucide-react'

export function Splash() {
  const navigate = useNavigate()
  const [animate, setAnimate] = useState(false)

  useEffect(() => {
    setAnimate(true)
    const timer = setTimeout(() => {
      navigate('/login')
    }, 4000)
    return () => clearTimeout(timer)
  }, [navigate])

  return (
    <div className="min-h-screen bg-gradient-to-br from-burgundy-50 via-white to-burgundy-50 flex items-center justify-center relative overflow-hidden">
      {/* Animated background elements */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-20 left-10 w-72 h-72 bg-burgundy-300 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob"></div>
        <div className="absolute top-40 right-10 w-72 h-72 bg-burgundy-200 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob animation-delay-2000"></div>
        <div className="absolute -bottom-8 left-20 w-72 h-72 bg-burgundy-400 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob animation-delay-4000"></div>
      </div>

      {/* Content */}
      <div className="relative z-10 text-center">
        <div className={`transition-all duration-1000 ${animate ? 'scale-100 opacity-100' : 'scale-75 opacity-0'}`}>
          <div className="flex justify-center mb-8">
            <Logo size="lg" />
          </div>

          <h1 className="text-5xl md:text-6xl font-bold mb-4 bg-gradient-to-r from-burgundy-600 to-burgundy-800 bg-clip-text text-transparent">
            SANO
          </h1>

          <p className="text-xl text-gray-600 mb-2 font-light">
            Sentience-Aware Neural Orchestrator
          </p>

          <p className="text-gray-500 flex items-center justify-center space-x-2">
            <Sparkles className="w-4 h-4 text-burgundy-500" />
            <span>Experience Intelligent Conversations</span>
            <Sparkles className="w-4 h-4 text-burgundy-500" />
          </p>

          {/* Loading indicator */}
          <div className="mt-12 flex justify-center space-x-1">
            <div className="w-2 h-2 bg-burgundy-600 rounded-full animate-bounce" style={{ animationDelay: '0s' }}></div>
            <div className="w-2 h-2 bg-burgundy-600 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
            <div className="w-2 h-2 bg-burgundy-600 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
          </div>
        </div>
      </div>

      {/* Animated blobs */}
      <style>{`
        @keyframes blob {
          0%, 100% { transform: translate(0, 0) scale(1); }
          33% { transform: translate(30px, -50px) scale(1.1); }
          66% { transform: translate(-20px, 20px) scale(0.9); }
        }
        .animate-blob {
          animation: blob 7s infinite;
        }
        .animation-delay-2000 {
          animation-delay: 2s;
        }
        .animation-delay-4000 {
          animation-delay: 4s;
        }
      `}</style>
    </div>
  )
}
