import { Eye, Zap, Brain, ShieldCheck, Lock, Users, ArrowRight, CheckCircle2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { AnimatedFlipCard } from '../components/AnimatedFlipCard'

export function Features() {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col pt-16">
      
      {/* SECTION 1: PAGE HEADER */}
      <section className="bg-gradient-to-br from-burgundy-900 to-burgundy-800 text-white py-24 px-4 text-center">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-5xl font-bold mb-6">Powering the Next Era of Proactive Support</h1>
          <h2 className="text-2xl font-light text-burgundy-100">
            Discover how SANO transforms everyday user actions into effortless, zero-query resolutions.
          </h2>
        </div>
      </section>

      {/* SECTION 2: CORE PLATFORM CAPABILITIES */}
      <section className="py-24 px-4">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold text-center text-gray-900 mb-16">Core Platform Capabilities</h2>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            <AnimatedFlipCard delay={0} className="card-glass card-animate p-8 rounded-2xl">
              <div className="w-14 h-14 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Eye className="w-7 h-7 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">1. Silent Behavioral Observer</h3>
              <p className="text-gray-600 leading-relaxed">
                SANO continuously monitors session activity—such as mouse velocity, dwell time on specific pages, and repeated navigation loops—to understand customer intent before they even reach for the chat button.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={100} className="card-glass card-animate p-8 rounded-2xl">
              <div className="w-14 h-14 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Zap className="w-7 h-7 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">2. Zero-Query Resolution Engine</h3>
              <p className="text-gray-600 leading-relaxed">
                When SANO predicts what a customer needs with high confidence, it displays an interactive proactive resolution card directly on the screen. Customers get instant answers, status updates, or credit offers without typing a single character.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={200} className="card-glass card-animate p-8 rounded-2xl">
              <div className="w-14 h-14 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Brain className="w-7 h-7 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">3. Multi-Step Intelligent Reasoning</h3>
              <p className="text-gray-600 leading-relaxed">
                Powered by modern LLM orchestration framework (LangGraph), SANO performs autonomous multi-step reasoning. It can look up order statuses, check refund eligibility, and fetch relevant records automatically.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={0} className="card-glass card-animate p-8 rounded-2xl">
              <div className="w-14 h-14 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <ShieldCheck className="w-7 h-7 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">4. Self-Reflection & Fact Verification</h3>
              <p className="text-gray-600 leading-relaxed">
                Say goodbye to AI hallucinations. SANO cross-checks every generated response against verified enterprise knowledge bases before presenting it on screen, ensuring 100% accurate, reliable assistance.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={100} className="card-glass card-animate p-8 rounded-2xl">
              <div className="w-14 h-14 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Lock className="w-7 h-7 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">5. Real-Time PII & Privacy Masking</h3>
              <p className="text-gray-600 leading-relaxed">
                Your data remains secure. SANO automatically detects and masks Personally Identifiable Information (such as names, account numbers, and email addresses) before processing, maintaining full compliance with global privacy regulations like GDPR and CCPA.
              </p>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={200} className="card-glass card-animate p-8 rounded-2xl">
              <div className="w-14 h-14 bg-burgundy-100 rounded-lg flex items-center justify-center mb-6">
                <Users className="w-7 h-7 text-burgundy-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">6. Frictionless Human Agent Escalation</h3>
              <p className="text-gray-600 leading-relaxed">
                If an issue requires human touch, SANO hands off the session to a live agent console. The agent receives the complete context history, predicted intent, and behavioral logs so customers never have to repeat themselves.
              </p>
            </AnimatedFlipCard>
          </div>
        </div>
      </section>

      {/* SECTION 3: HOW SANO COMPARES */}
      <section className="py-24 px-4 bg-white">
        <div className="max-w-5xl mx-auto">
          <h2 className="text-4xl font-bold text-center text-gray-900 mb-16">How SANO Compares</h2>
          
          <div className="overflow-x-auto rounded-2xl border border-gray-200 shadow-sm">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-gray-50 text-gray-900">
                  <th className="p-6 font-bold border-b border-gray-200 w-1/3">Feature</th>
                  <th className="p-6 font-bold border-b border-gray-200 w-1/3 text-gray-500">Traditional Chatbots</th>
                  <th className="p-6 font-bold border-b border-gray-200 w-1/3 text-burgundy-700 bg-burgundy-50/50">SANO Platform</th>
                </tr>
              </thead>
              <tbody className="bg-white text-gray-700">
                <tr className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                  <td className="p-6 font-semibold">Interaction Model</td>
                  <td className="p-6">Reactive (Waits for user input)</td>
                  <td className="p-6 font-medium text-burgundy-900 bg-burgundy-50/30">Proactive & Zero-Query</td>
                </tr>
                <tr className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                  <td className="p-6 font-semibold">Context Awareness</td>
                  <td className="p-6">Text inputs only</td>
                  <td className="p-6 font-medium text-burgundy-900 bg-burgundy-50/30">Behavioral signals, navigation, & dwell time</td>
                </tr>
                <tr className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                  <td className="p-6 font-semibold">Accuracy Guardrails</td>
                  <td className="p-6">Prone to hallucinations</td>
                  <td className="p-6 font-medium text-burgundy-900 bg-burgundy-50/30">Self-Reflection fact verification loop</td>
                </tr>
                <tr className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                  <td className="p-6 font-semibold">Data Protection</td>
                  <td className="p-6">Basic encryption</td>
                  <td className="p-6 font-medium text-burgundy-900 bg-burgundy-50/30">Automatic real-time PII masking</td>
                </tr>
                <tr className="hover:bg-gray-50 transition-colors">
                  <td className="p-6 font-semibold">Agent Handoff</td>
                  <td className="p-6">User starts over</td>
                  <td className="p-6 font-medium text-burgundy-900 bg-burgundy-50/30">Full contextual timeline transferred</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* SECTION 4: ENTERPRISE INTEGRATIONS */}
      <section className="py-24 px-4 bg-gray-50">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-gray-900 mb-6">Works Seamlessly With Your Existing Tech Stack</h2>
          <p className="text-xl text-gray-600 mb-16">SANO acts as an intelligent layer on top of your current tools.</p>
          
          <div className="space-y-6 text-left">
            <AnimatedFlipCard delay={0} className="card-glass card-animate p-6 rounded-2xl flex items-start space-x-4">
              <CheckCircle2 className="w-6 h-6 text-burgundy-600 shrink-0 mt-1" />
              <div>
                <h4 className="text-lg font-bold text-gray-900">CRM & Ticketing Systems</h4>
                <p className="text-gray-600 mt-1">Direct synchronization for real-time customer data updates.</p>
              </div>
            </AnimatedFlipCard>
            
            <AnimatedFlipCard delay={100} className="card-glass card-animate p-6 rounded-2xl flex items-start space-x-4">
              <CheckCircle2 className="w-6 h-6 text-burgundy-600 shrink-0 mt-1" />
              <div>
                <h4 className="text-lg font-bold text-gray-900">Knowledge Repositories</h4>
                <p className="text-gray-600 mt-1">Fast ingestion of enterprise FAQs, PDF documents, and SQL databases.</p>
              </div>
            </AnimatedFlipCard>

            <AnimatedFlipCard delay={200} className="card-glass card-animate p-6 rounded-2xl flex items-start space-x-4">
              <CheckCircle2 className="w-6 h-6 text-burgundy-600 shrink-0 mt-1" />
              <div>
                <h4 className="text-lg font-bold text-gray-900">Billing & Payment Gateways</h4>
                <p className="text-gray-600 mt-1">Automated status tracking and secure refund initiation.</p>
              </div>
            </AnimatedFlipCard>
          </div>
        </div>
      </section>

      {/* SECTION 5: CALL TO ACTION (CTA) */}
      <section className="py-24 px-4 bg-white">
        <div className="max-w-4xl mx-auto bg-gradient-to-br from-burgundy-600 to-burgundy-700 rounded-3xl p-12 text-center text-white shadow-burgundy-lg card-animate">
          <h2 className="text-4xl font-bold mb-4">Experience Proactive Support in Action</h2>
          <p className="text-burgundy-100 text-xl mb-10">See how SANO reduces customer wait times to zero.</p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/chat" className="inline-flex items-center justify-center bg-white text-burgundy-600 font-bold px-8 py-4 rounded-xl hover:bg-burgundy-50 transition-smooth">
              Launch Live Demo <ArrowRight className="ml-2 w-5 h-5" />
            </Link>
            <Link to="/dashboard" className="inline-flex items-center justify-center border-2 border-white text-white font-bold px-8 py-4 rounded-xl hover:bg-white/10 transition-smooth">
              View Dashboard
            </Link>
          </div>
        </div>
      </section>
      
    </div>
  )
}
