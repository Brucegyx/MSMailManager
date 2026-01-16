import { useState } from 'react'
import { Mail, Sparkles } from 'lucide-react'
import axios from 'axios'

const API_URL = 'http://localhost:8000'

export default function Login() {
  const [loading, setLoading] = useState(false)

  const handleLogin = async () => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_URL}/auth/login`)
      window.location.href = response.data.auth_url
    } catch (error) {
      console.error('Login error:', error)
      alert('Failed to initiate login')
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full mb-4">
            <Mail className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            MS Mail Manager
          </h1>
          <p className="text-gray-600">
            Manage your Outlook emails with AI
          </p>
        </div>

        <div className="space-y-4">
          <button
            onClick={handleLogin}
            disabled={loading}
            className="w-full bg-gradient-to-r from-purple-600 to-blue-600 text-white py-3 rounded-lg font-semibold hover:from-purple-700 hover:to-blue-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading ? (
              'Connecting...'
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                Sign in with Microsoft
              </>
            )}
          </button>

          <div className="text-center text-sm text-gray-500 mt-6">
            <p>Your data stays on your device</p>
            <p>Open source • Self-hosted</p>
          </div>
        </div>
      </div>
    </div>
  )
}
