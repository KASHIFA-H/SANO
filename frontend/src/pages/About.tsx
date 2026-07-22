import { Sparkles, CheckCircle2, Shield, Users, Search, Brain, CheckSquare } from 'lucide-react'
import { AnimatedFlipCard } from '../components/AnimatedFlipCard'

export function About() {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* SECTION 1: HERO BANNER */}
      <section className="bg-gradient-to-br from-burgundy-900 to-burgundy-800 text-white py-24 px-4 text-center">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-5xl font-bold mb-6">About SANO</h1>
          <h2 className="text-2xl font-light text-burgundy-100 mb-8">
            Transforming Customer Support from Reactive to Predictive.
          </h2>
          <p className="text-xl leading-relaxed text-gray-200">
            The Sentience-Aware Neural Orchestrator (SANO) is a next-generation AI platform designed to replace frustrating, rule-based chatbots and traditional contact centers. Rather than waiting for you to type out a problem, SANO works quietly in the background—understanding your context and resolving issues before you even have to ask.
          </p>
        </div>
      </section>

      <div className="flex-1 max-w-6xl mx-auto w-full px-4 py-16 space-y-24">
        
        {/* SECTION 2: THE SANO DIFFERENCE */}
        <section className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-gray-900 mb-6">A Better Way to Get Help</h2>
          <p className="text-xl text-gray-600 leading-relaxed">
            Traditional customer service forces people to navigate complex menus, wait on hold, or explain their problems over and over to different agents. SANO introduces <strong>Zero-Query Support</strong>. By reading subtle behavioral signals—like navigation loops, long dwell times on support articles, or pending order updates—SANO instantly delivers personalized, accurate assistance right when you need it.
          </p>
        </section>

        {/* SECTION 3: CORE CAPABILITIES */}
        <section>
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">Core Capabilities</h2>
          <div className="grid md:grid-cols-2 gap-8">
            <AnimatedFlipCard delay={0} className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition-smooth">
              <div className="w-12 h-12 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Sparkles className="w-6 h-6 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">1. Zero-Query Resolution</h3>
              <p className="text-gray-600 leading-relaxed">
                Anticipates what you need and offers solutions automatically without forcing you to type lengthy prompts.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={100} className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition-smooth">
              <div className="w-12 h-12 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <CheckCircle2 className="w-6 h-6 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">2. Fact-Verified Accuracy</h3>
              <p className="text-gray-600 leading-relaxed">
                Operates with an internal self-reflection loop that verifies every response against official guidelines before sharing it, ensuring accurate answers every time.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={200} className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition-smooth">
              <div className="w-12 h-12 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Shield className="w-6 h-6 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">3. Built-In Privacy & Security</h3>
              <p className="text-gray-600 leading-relaxed">
                Automatically protects sensitive personal information (like account numbers and contact details) before any processing takes place.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={300} className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition-smooth">
              <div className="w-12 h-12 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Users className="w-6 h-6 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">4. Seamless Human Team Handoff</h3>
              <p className="text-gray-600 leading-relaxed">
                If a complex situation requires human assistance, SANO transfers your entire context directly to a support agent so you never have to repeat yourself.
              </p>
            </AnimatedFlipCard>
          </div>
        </section>

        {/* SECTION 4: HOW IT WORKS */}
        <section className="bg-white rounded-3xl p-12 shadow-sm border border-gray-100">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">How It Works (In 3 Simple Steps)</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <AnimatedFlipCard delay={0} className="text-center space-y-4">
              <div className="w-16 h-16 mx-auto bg-gray-50 rounded-full flex items-center justify-center border border-gray-100">
                <Search className="w-8 h-8 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900">Observe & Understand</h3>
              <p className="text-gray-600">
                SANO detects subtle context clues as you browse, such as looking for a package update or hovering over return policies.
              </p>
            </AnimatedFlipCard>
            
            <AnimatedFlipCard delay={100} className="text-center space-y-4">
              <div className="w-16 h-16 mx-auto bg-gray-50 rounded-full flex items-center justify-center border border-gray-100">
                <Brain className="w-8 h-8 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900">Predict & Reason</h3>
              <p className="text-gray-600">
                The AI engine analyzes the situation and securely retrieves verified information to find the right resolution.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={200} className="text-center space-y-4">
              <div className="w-16 h-16 mx-auto bg-gray-50 rounded-full flex items-center justify-center border border-gray-100">
                <CheckSquare className="w-8 h-8 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900">Resolve Effortlessly</h3>
              <p className="text-gray-600">
                A helpful solution card appears on screen with the exact answer, order status, or action button you need.
              </p>
            </AnimatedFlipCard>
          </div>
        </section>
      </div>
    </div>
  )
}
