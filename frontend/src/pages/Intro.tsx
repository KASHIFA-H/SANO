import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Logo } from '../components/Logo'

export function Intro({ onComplete }: { onComplete: () => void }) {
  const [stage, setStage] = useState(0)

  useEffect(() => {
    // Start scale-in animation
    const t1 = setTimeout(() => setStage(1), 100)
    
    // Start gradient shine sweep
    const t2 = setTimeout(() => setStage(2), 1000)
    
    // Start fade out
    const t3 = setTimeout(() => setStage(3), 3000)
    
    // Trigger completion
    const t4 = setTimeout(() => onComplete(), 3500)

    return () => {
      clearTimeout(t1)
      clearTimeout(t2)
      clearTimeout(t3)
      clearTimeout(t4)
    }
  }, [onComplete])

  return (
    <div className={`min-h-screen bg-gradient-to-br from-burgundy-50 via-white to-burgundy-50 flex items-center justify-center transition-opacity duration-500 ${stage === 3 ? 'opacity-0' : 'opacity-100'}`}>
      
      {/* Background blobs for extra aesthetics */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-burgundy-200 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-pulse"></div>
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-burgundy-300 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-pulse" style={{ animationDelay: '1s' }}></div>
      </div>

      <div className={`relative z-10 transform transition-all duration-1000 ease-out ${stage >= 1 ? 'scale-100 opacity-100 translate-y-0' : 'scale-50 opacity-0 translate-y-12'}`}>
        <div className="relative overflow-hidden p-8 rounded-3xl">
          <div className="flex flex-col items-center">
            <Logo size="xl" />
            
            <h2 className="mt-6 text-2xl text-gray-500 font-light tracking-widest uppercase opacity-80">
              Initializing Neural Engine...
            </h2>
          </div>
          
          {/* Gradient Shine Effect */}
          <div 
            className={`absolute top-0 left-0 h-full w-full bg-gradient-to-r from-transparent via-white to-transparent opacity-60 transform transition-transform duration-1500 ease-in-out ${stage >= 2 ? 'translate-x-full' : '-translate-x-full'}`}
            style={{ width: '150%' }}
          />
        </div>
      </div>
    </div>
  )
}
