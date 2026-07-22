import { Navbar } from '../components/Navbar'
import { Link } from 'react-router-dom'

const createPlaceholder = (title: string, content: string) => {
  return function PlaceholderPage() {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-col">
        <div className="flex-1 max-w-4xl mx-auto w-full px-4 py-20 mt-16 flex flex-col items-center justify-center text-center">
          <h1 className="text-4xl font-bold mb-6 text-burgundy-700">{title}</h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl whitespace-pre-line text-left leading-relaxed">{content}</p>
          <Link to="/home" className="btn-burgundy">Return Home</Link>
        </div>
      </div>
    )
  }
}

export const Pricing = createPlaceholder('Pricing', 'Flexible pricing plans designed for teams of all sizes.')
export const Security = createPlaceholder('Security', 'Enterprise-grade security, bank-level encryption, and strict data protection.')
export const Blog = createPlaceholder('Blog', 'Read the latest updates, AI insights, and product news.')
export const Privacy = createPlaceholder('Privacy Policy', 'Your privacy is our priority. Learn how we handle and protect your data.')
export const Terms = createPlaceholder('Terms of Service', 'Read the terms and conditions for using SANO.')
