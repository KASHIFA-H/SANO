import { useState } from 'react'

export function Contact() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [message, setMessage] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    // Construct the mailto link
    const subject = encodeURIComponent(`Contact Form Submission from ${name}`)
    const body = encodeURIComponent(`Name: ${name}\nEmail: ${email}\n\nMessage:\n${message}`)
    const mailtoUrl = `mailto:kashifa.net@gmail.com?subject=${subject}&body=${body}`
    
    // Open default mail client
    window.location.href = mailtoUrl
    
    alert("Opening your email client to send the message!")
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <div className="flex-1 max-w-4xl mx-auto w-full px-4 py-20 mt-16">
        <h1 className="text-4xl font-bold mb-8 text-center text-burgundy-700">Contact Us</h1>
        <div className="bg-white p-8 rounded-2xl shadow-lg border border-gray-100 max-w-2xl mx-auto">
          <p className="text-gray-600 mb-6 text-center text-lg">
            Have questions or need assistance? Reach out to us directly:
          </p>
          <form className="space-y-6" onSubmit={handleSubmit}>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Name</label>
              <input 
                type="text" 
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full px-4 py-3 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 focus:ring-burgundy-500" 
                placeholder="Your name" 
                required 
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Email</label>
              <input 
                type="email" 
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-4 py-3 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 focus:ring-burgundy-500" 
                placeholder="Your email" 
                required 
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Message</label>
              <textarea 
                rows={4} 
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                className="w-full px-4 py-3 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 focus:ring-burgundy-500" 
                placeholder="How can we help?" 
                required
              ></textarea>
            </div>
            <button type="submit" className="w-full btn-burgundy text-lg py-3">
              Send Message to kashifa.net@gmail.com
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
