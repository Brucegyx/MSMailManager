import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import Login from './pages/Login'
import Chat from './pages/Chat'
import AuthCallback from './pages/AuthCallback'
import './App.css'

function App() {
  const [sessionId, setSessionId] = useState<string | null>(
    localStorage.getItem('sessionId')
  )

  useEffect(() => {
    if (sessionId) {
      localStorage.setItem('sessionId', sessionId)
    } else {
      localStorage.removeItem('sessionId')
    }
  }, [sessionId])

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={
            sessionId ? <Navigate to="/chat" /> : <Navigate to="/login" />
          }
        />
        <Route
          path="/login"
          element={
            sessionId ? <Navigate to="/chat" /> : <Login />
          }
        />
        <Route
          path="/chat"
          element={
            sessionId ? (
              <Chat
                sessionId={sessionId}
                onLogout={() => setSessionId(null)}
              />
            ) : (
              <Navigate to="/login" />
            )
          }
        />
        {/* Remove /auth/callback route; only keep /auth/success */}
        <Route
          path="/auth/success"
          element={<AuthCallback onAuth={setSessionId} />}
        />
        <Route
          path="/auth/callback"
          element={<Navigate to="/login" />} // Optional: Redirect to login if hit accidentally
        />
      </Routes>
    </BrowserRouter>
  )
}

export default App
