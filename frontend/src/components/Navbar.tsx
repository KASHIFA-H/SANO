import { Menu, X } from 'lucide-react'
import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Logo } from './Logo'
import { useAuth } from '../context/AuthContext'

export function Navbar() {
  const [isOpen, setIsOpen] = useState(false)
  const location = useLocation()
  const { user, logout } = useAuth()
  const isAuthPage = ['/login', '/signup', '/splash'].includes(location.pathname)

  if (isAuthPage) return null

  return (
    <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-lg border-b border-burgundy-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/home" className="flex items-center">
            <Logo size="sm" />
          </Link>

          {/* Desktop Menu */}
          <div className="hidden md:flex items-center space-x-8">
            <Link to="/home" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
              Home
            </Link>
            {user && (
              <>
                <Link to="/chat" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
                  Chat
                </Link>
                <Link to="/websites" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
                  Websites
                </Link>
              </>
            )}
            <Link to="/about" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
              About
            </Link>
            <Link to="/features" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
              Features
            </Link>
            <Link to="/contact" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
              Contact
            </Link>
            <div className="flex items-center space-x-3">
              {user ? (
                <>
                  <Link to="/accounts" className="text-gray-600 hover:text-burgundy-600 transition-smooth mr-4 text-sm font-medium cursor-pointer">
                    {user.email}
                  </Link>
                  <button onClick={logout} className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
                    Sign Out
                  </button>
                </>
              ) : (
                <>
                  <Link to="/login" className="text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
                    Sign In
                  </Link>
                  <Link to="/signup" className="btn-burgundy">Sign Up</Link>
                </>
              )}
            </div>
          </div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden"
            onClick={() => setIsOpen(!isOpen)}
          >
            {isOpen ? (
              <X className="w-6 h-6 text-burgundy-600" />
            ) : (
              <Menu className="w-6 h-6 text-burgundy-600" />
            )}
          </button>
        </div>

        {/* Mobile Menu */}
        {isOpen && (
          <div className="md:hidden pb-4 space-y-3">
            <Link
              to="/home"
              className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium"
            >
              Home
            </Link>
            {user && (
              <>
                <Link
                  to="/chat"
                  className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium"
                >
                  Chat
                </Link>
                <Link
                  to="/websites"
                  className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium"
                >
                  Websites
                </Link>
              </>
            )}
            <Link
              to="/about"
              className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium"
            >
              About
            </Link>
            <Link
              to="/features"
              className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium"
            >
              Features
            </Link>
            <Link
              to="/contact"
              className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium"
            >
              Contact
            </Link>
            {user ? (
              <>
                <Link to="/accounts" className="block px-4 py-2 text-gray-600 hover:text-burgundy-600 transition-smooth text-sm font-medium border-b border-gray-100">
                  {user.email}
                </Link>
                <button onClick={logout} className="w-full text-left block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
                  Sign Out
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="block px-4 py-2 text-gray-700 hover:text-burgundy-600 transition-smooth font-medium">
                  Sign In
                </Link>
                <Link to="/signup" className="w-full btn-burgundy block text-center">Sign Up</Link>
              </>
            )}
          </div>
        )}
      </div>
    </nav>
  )
}
