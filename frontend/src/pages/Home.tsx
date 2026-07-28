import { Zap, Brain, MessageSquare, BarChart3, Sparkles, Flame, Shield, Zap as ZapIcon, Users, TrendingUp, Code, Cpu } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Logo } from '../components/Logo'
import { AnimatedFlipCard } from '../components/AnimatedFlipCard'
import { useAuth } from '../context/AuthContext'

export function Home() {
  const { user } = useAuth()
  
  return (
    <div className="w-full overflow-hidden">
      {/* Hero Section */}
      <section className="relative min-h-screen flex items-center justify-center px-4 py-20 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-burgundy-600/10 via-transparent to-burgundy-700/10"></div>
        
        {/* Animated background elements */}
        <div className="absolute inset-0 overflow-hidden">
          {/* Animated flowing net */}
          <div className="absolute inset-0 opacity-10 animate-flow-net pointer-events-none">
            <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <pattern id="net" width="40" height="40" patternUnits="userSpaceOnUse">
                  <path d="M 40 0 L 0 40 M 0 0 L 40 40" fill="none" stroke="#d9438b" strokeWidth="1" opacity="0.5"/>
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill="url(#net)" />
            </svg>
          </div>
          
          {/* Floating Balloons and Strings */}
          <div className="absolute top-1/4 left-1/4 animate-float-balloon opacity-20 pointer-events-none">
            <div className="w-32 h-40 bg-burgundy-400 rounded-[50%] blur-xl relative">
              <div className="absolute -bottom-20 left-1/2 w-1 h-20 bg-burgundy-400 animate-float-string opacity-50 blur-sm"></div>
            </div>
          </div>
          <div className="absolute top-1/3 right-1/4 animate-float-balloon animation-delay-2000 opacity-20 pointer-events-none">
            <div className="w-24 h-32 bg-burgundy-500 rounded-[50%] blur-xl relative">
              <div className="absolute -bottom-16 left-1/2 w-1 h-16 bg-burgundy-500 animate-float-string opacity-50 blur-sm"></div>
            </div>
          </div>
          <div className="absolute bottom-1/4 left-1/3 animate-float-balloon animation-delay-4000 opacity-20 pointer-events-none">
            <div className="w-40 h-48 bg-burgundy-300 rounded-[50%] blur-xl relative">
              <div className="absolute -bottom-24 left-1/2 w-1 h-24 bg-burgundy-300 animate-float-string opacity-50 blur-sm"></div>
            </div>
          </div>
          
          {/* Floating Bubbles */}
          {[...Array(6)].map((_, i) => (
            <div 
              key={i} 
              className="absolute animate-float-bubble pointer-events-none rounded-full bg-white border border-burgundy-200"
              style={{
                left: `${10 + i * 15}%`,
                width: `${20 + Math.random() * 40}px`,
                height: `${20 + Math.random() * 40}px`,
                bottom: '-50px',
                animationDuration: `${3 + Math.random() * 5}s`,
                animationDelay: `${Math.random() * 2}s`
              }}
            ></div>
          ))}

          {/* Removed Flowing Ribbons as per request */}

          {/* Blobs */}
          <div className="absolute top-20 left-10 w-96 h-96 bg-burgundy-300 rounded-full mix-blend-multiply filter blur-3xl opacity-10 animate-blob pointer-events-none"></div>
          <div className="absolute top-40 right-10 w-96 h-96 bg-burgundy-200 rounded-full mix-blend-multiply filter blur-3xl opacity-10 animate-blob animation-delay-2000 pointer-events-none"></div>
          <div className="absolute -bottom-32 left-20 w-96 h-96 bg-burgundy-400 rounded-full mix-blend-multiply filter blur-3xl opacity-10 animate-blob animation-delay-4000 pointer-events-none"></div>
        </div>

        <div className="relative max-w-7xl mx-auto grid md:grid-cols-2 gap-12 items-center">
          <div className="space-y-8">
            <div className="space-y-4">
              <div className="inline-flex items-center space-x-2 px-4 py-2 bg-burgundy-100 rounded-full">
                <Sparkles className="w-4 h-4 text-burgundy-600" />
                <span className="text-sm font-semibold text-burgundy-700">Predictive Customer Support</span>
              </div>
              <h1 className="text-6xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-burgundy-600 via-burgundy-700 to-burgundy-800 bg-clip-text text-transparent leading-tight">
                Predictive AI for Zero-Query Resolutions
              </h1>
              <p className="text-2xl text-gray-700 font-light">
                SANO is a next-generation AI platform that transforms customer support from <span className="font-semibold text-burgundy-600">reactive to predictive</span>
              </p>
            </div>

            <p className="text-xl text-gray-600 max-w-xl leading-relaxed">
              By analyzing user behavior and contextual signals in real-time, SANO anticipates issues and provides "zero-query" resolutions—solving problems before the customer even has to ask. It's a seamless, intelligent layer that enhances user experience, reduces agent workload, and drives customer satisfaction to new heights.
            </p>

            <div className="flex flex-col sm:flex-row gap-4 pt-4">
              {user ? (
                <>
                  <Link to="/chat" className="btn-burgundy px-8 py-4 text-lg font-semibold">
                    Start Chatting
                  </Link>
                </>
              ) : (
                <>
                  <Link to="/signup" className="btn-burgundy px-8 py-4 text-lg font-semibold">
                    Start Free Trial
                  </Link>
                  <Link to="/login" className="btn-burgundy-outline px-8 py-4 text-lg font-semibold">
                    Sign In
                  </Link>
                </>
              )}
            </div>

            <div className="flex items-center space-x-6 text-sm text-gray-600">
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <span>No credit card required</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <span>14-day free trial</span>
              </div>
            </div>
          </div>

          {/* Hero Image - Neural visualization */}
          <div className="relative hidden md:flex items-center justify-center h-96">
            <div className="relative w-full h-full">
              <div className="absolute inset-0 bg-gradient-to-br from-burgundy-600/20 to-burgundy-700/20 rounded-3xl blur-2xl"></div>
              <svg className="w-full h-full" viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">
                {/* Neural network visualization */}
                <defs>
                  <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style={{ stopColor: '#d9438b', stopOpacity: 1 }} />
                    <stop offset="100%" style={{ stopColor: '#c41f6e', stopOpacity: 1 }} />
                  </linearGradient>
                </defs>

                {/* Nodes */}
                {[
                  [200, 50], [100, 150], [300, 150], [80, 250], [200, 280], [320, 250], [150, 350], [250, 350]
                ].map((pos, i) => (
                  <g key={i}>
                    <circle cx={pos[0]} cy={pos[1]} r="8" fill="url(#grad1)" opacity="0.8" />
                    <circle cx={pos[0]} cy={pos[1]} r="8" fill="url(#grad1)" opacity="0.3" r="16" />
                  </g>
                ))}

                {/* Connections */}
                <line x1="200" y1="50" x2="100" y2="150" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="200" y1="50" x2="300" y2="150" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="100" y1="150" x2="80" y2="250" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="100" y1="150" x2="200" y2="280" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="300" y1="150" x2="320" y2="250" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="300" y1="150" x2="200" y2="280" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="80" y1="250" x2="150" y2="350" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="320" y1="250" x2="250" y2="350" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="200" y1="280" x2="150" y2="350" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
                <line x1="200" y1="280" x2="250" y2="350" stroke="url(#grad1)" strokeWidth="2" opacity="0.4" />
              </svg>
            </div>
          </div>
        </div>
      </section>

      {/* Features Showcase */}
      <section className="relative py-24 px-4 bg-gradient-to-b from-white to-burgundy-50 overflow-hidden">
        {/* Abstract Background Animation */}
        <div className="absolute inset-0 pointer-events-none opacity-50">
          <div className="absolute -top-40 -right-40 w-[800px] h-[800px] bg-burgundy-200 rounded-full mix-blend-multiply filter blur-[100px] opacity-40 animate-blob"></div>
          <div className="absolute -bottom-40 -left-40 w-[600px] h-[600px] bg-burgundy-300 rounded-full mix-blend-multiply filter blur-[120px] opacity-30 animate-blob animation-delay-4000"></div>
          <svg className="absolute inset-0 w-full h-full opacity-40" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <pattern id="hexagons" width="50" height="86.6" patternUnits="userSpaceOnUse" patternTransform="scale(0.5)">
                <path d="M25 0 L50 14.4 L50 43.3 L25 57.7 L0 43.3 L0 14.4 Z" fill="none" stroke="#d9438b" strokeWidth="1" opacity="0.6" />
                <path d="M25 86.6 L50 72.2 L50 43.3 L25 57.7 L0 43.3 L0 72.2 Z" fill="none" stroke="#d9438b" strokeWidth="1" opacity="0.6" />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill="url(#hexagons)" className="animate-pulse" />
          </svg>
        </div>

        <div className="relative z-10 max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
              Powerful Features
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Everything you need for intelligent, context-aware conversations
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {[
              { icon: Brain, title: 'Neural Intelligence', desc: 'Advanced AI that understands context and nuance' },
              { icon: MessageSquare, title: 'Natural Conversations', desc: 'Human-like dialogue that feels authentic' },
              { icon: Flame, title: 'Real-time Responses', desc: 'Lightning-fast processing for instant replies' },
              { icon: BarChart3, title: 'Advanced Analytics', desc: 'Detailed insights into your conversations' },
              { icon: Shield, title: 'Enterprise Security', desc: 'Bank-level encryption and data protection' },
              { icon: Users, title: 'Team Collaboration', desc: 'Share sessions and insights with your team' },
            ].map((feature, idx) => (
              <AnimatedFlipCard
                key={idx}
                delay={idx * 100}
                className="card-glass card-animate p-8 rounded-2xl cursor-pointer group"
              >
                <feature.icon className="w-14 h-14 text-burgundy-600 mb-6 group-hover:scale-110 transition-smooth" />
                <h3 className="text-xl font-semibold mb-3 text-gray-900">{feature.title}</h3>
                <p className="text-gray-600 leading-relaxed">{feature.desc}</p>
              </AnimatedFlipCard>
            ))}
          </div>
        </div>
      </section>

      {/* Live Chat Demo Section */}
      <section className="relative py-24 px-4 bg-white overflow-hidden">
        {/* Abstract Background Animation */}
        <div className="absolute inset-0 pointer-events-none opacity-50">
          <div className="absolute top-1/4 left-10 w-[600px] h-[600px] bg-burgundy-100 rounded-full mix-blend-multiply filter blur-[100px] opacity-60 animate-blob"></div>
          <div className="absolute bottom-1/4 right-10 w-[500px] h-[500px] bg-burgundy-200 rounded-full mix-blend-multiply filter blur-[80px] opacity-50 animate-blob animation-delay-2000"></div>
          
          <svg className="absolute inset-0 w-full h-full opacity-40" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <pattern id="plus-grid" width="60" height="60" patternUnits="userSpaceOnUse">
                <path d="M 30 25 L 30 35 M 25 30 L 35 30" fill="none" stroke="#d9438b" strokeWidth="2" opacity="0.4" className="animate-pulse" />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill="url(#plus-grid)" />
          </svg>
        </div>
        
        <div className="relative z-10 max-w-6xl mx-auto">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-4xl font-bold text-gray-900 mb-6">
                Support without a single keystroke
              </h2>
              <p className="text-lg text-gray-600 mb-8">
                SANO integrates seamlessly into any platform. It analyzes cursor movements, waiting times, and user behavior to step in exactly when needed, offering help without the user ever having to type a query.
              </p>
              <ul className="space-y-4">
                {['Behavioral intent detection', 'Cursor movement analysis', 'Frustration & dwell time tracking', 'Proactive resolution delivery'].map((item, i) => (
                  <li key={i} className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-burgundy-600 rounded-full"></div>
                    <span className="text-gray-700 font-medium">{item}</span>
                  </li>
                ))}
              </ul>
              <Link to="/chat" className="btn-burgundy inline-block mt-8">
                Try Now
              </Link>
            </div>
            <div className="relative">
              <div className="card-glass card-animate p-6 rounded-2xl shadow-burgundy-lg">
                <div className="space-y-4">
                  <div className="flex justify-end">
                    <div className="bg-burgundy-600 text-white px-4 py-2 rounded-lg rounded-tr-none max-w-xs text-sm">
                      What can you help me with?
                    </div>
                  </div>
                  <div className="flex justify-start">
                    <div className="bg-gray-100 text-gray-800 px-4 py-2 rounded-lg rounded-tl-none max-w-xs text-sm">
                      I can assist with order tracking, billing inquiries, account management, and much more!
                    </div>
                  </div>
                  <div className="flex justify-end">
                    <div className="bg-burgundy-600 text-white px-4 py-2 rounded-lg rounded-tr-none max-w-xs text-sm">
                      Tell me about your capabilities
                    </div>
                  </div>
                  <div className="flex justify-start">
                    <div className="bg-gray-100 text-gray-800 px-4 py-2 rounded-lg rounded-tl-none max-w-lg text-sm">
                      I leverage advanced neural networks to understand context and provide meaningful responses to your queries...
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>


      {/* How It Works Section */}
      <section className="relative py-24 px-4 bg-white overflow-hidden">
        {/* Abstract Background Animation */}
        <div className="absolute inset-0 pointer-events-none opacity-80">
          <div className="absolute top-0 right-1/4 w-[500px] h-[500px] bg-burgundy-300 rounded-full mix-blend-multiply filter blur-[80px] opacity-70 animate-blob animation-delay-2000"></div>
          <div className="absolute bottom-0 left-1/4 w-[400px] h-[400px] bg-burgundy-400 rounded-full mix-blend-multiply filter blur-[100px] opacity-60 animate-blob"></div>
          
          <svg className="absolute inset-0 w-full h-full opacity-50" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <pattern id="dots" width="40" height="40" patternUnits="userSpaceOnUse">
                <circle cx="2" cy="2" r="2" fill="#9f1239" opacity="0.8" className="animate-pulse" />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill="url(#dots)" />
          </svg>
        </div>

        <div className="relative z-10 max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">How SANO Works</h2>
            <p className="text-xl text-gray-600">Intelligent customer support orchestration at every step</p>
          </div>

          <div className="grid md:grid-cols-4 gap-8">
            {[
              { step: '1', title: 'Customer Initiates', desc: 'Customer starts a conversation via chat, web, or mobile' },
              { step: '2', title: 'AI Analysis', desc: 'SANO analyzes intent, context, and customer behavior' },
              { step: '3', title: 'Auto-Resolution', desc: 'AI generates responses from knowledge base with confidence scoring' },
              { step: '4', title: 'Smart Escalation', desc: 'Routes to human agents when needed for complex issues' },
            ].map((item, i) => (
              <AnimatedFlipCard key={i} delay={i * 150} className="card-glass card-animate p-6 rounded-2xl text-center">
                <div className="w-12 h-12 bg-gradient-to-br from-burgundy-600 to-burgundy-700 text-white rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                  {item.step}
                </div>
                <h3 className="text-lg font-semibold mb-2 text-gray-900">{item.title}</h3>
                <p className="text-gray-600">{item.desc}</p>
              </AnimatedFlipCard>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 bg-gradient-to-br from-burgundy-50 to-white">
        <div className="max-w-4xl mx-auto gradient-burgundy rounded-3xl p-12 text-white text-center shadow-burgundy-lg">
          <h2 className="text-4xl font-bold mb-4">Ready to Transform Your Conversations?</h2>
          <p className="text-burgundy-100 mb-8 text-lg">
            Join thousands of professionals using SANO for smarter, more meaningful interactions
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            {user ? (
              <>
                <Link to="/chat" className="inline-block bg-white text-burgundy-600 font-semibold px-8 py-3 rounded-lg hover:bg-burgundy-50 transition-smooth">
                  Start Chatting
                </Link>
              </>
            ) : (
              <>
                <Link to="/signup" className="inline-block bg-white text-burgundy-600 font-semibold px-8 py-3 rounded-lg hover:bg-burgundy-50 transition-smooth">
                  Start Free Trial
                </Link>
                <Link to="/login" className="inline-block border-2 border-white text-white font-semibold px-8 py-3 rounded-lg hover:bg-white/10 transition-smooth">
                  Sign In
                </Link>
              </>
            )}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12 px-4">
        <div className="max-w-6xl mx-auto">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <Logo size="md" />
              <p className="text-gray-500 text-sm mt-4">Transforming conversations with AI intelligence.</p>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Product</h4>
              <ul className="space-y-2 text-sm">
                <li><Link to="/features" className="hover:text-white transition">Features</Link></li>
                <li><Link to="/pricing" className="hover:text-white transition">Pricing</Link></li>
                <li><Link to="/security" className="hover:text-white transition">Security</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Company</h4>
              <ul className="space-y-2 text-sm">
                <li><Link to="/about" className="hover:text-white transition">About</Link></li>
                <li><Link to="/blog" className="hover:text-white transition">Blog</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Legal</h4>
              <ul className="space-y-2 text-sm">
                <li><Link to="/privacy" className="hover:text-white transition">Privacy</Link></li>
                <li><Link to="/terms" className="hover:text-white transition">Terms</Link></li>
                <li><Link to="/contact" className="hover:text-white transition">Contact</Link></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 pt-8 text-center text-sm">
            <p>&copy; 2024 SANO - Sentience-Aware Neural Orchestrator. All rights reserved.</p>
          </div>
        </div>
      </footer>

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
