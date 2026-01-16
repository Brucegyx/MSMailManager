import { useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Loader2 } from 'lucide-react'

interface AuthCallbackProps {
  onAuth: (sessionId: string) => void
}

export default function AuthCallback({ onAuth }: AuthCallbackProps) {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()

  useEffect(() => {
    const session = searchParams.get('session')
    
    if (session) {
      onAuth(session)
      navigate('/chat')
    } else {
      navigate('/login')
    }
  }, [searchParams, onAuth, navigate])

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <Loader2 className="w-12 h-12 text-white animate-spin mx-auto mb-4" />
        <p className="text-white text-lg">Completing authentication...</p>
      </div>
    </div>
  )
}
