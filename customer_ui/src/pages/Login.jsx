import { useState } from 'react'
import axios from 'axios'

export default function Login({ onLogin }) {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async () => {
    if (!name.trim() || !email.trim()) {
      setError('Please fill in both fields')
      return
    }
    setLoading(true)
    setError('')
    try {
      const res = await axios.post('http://localhost:8000/api/v1/auth/login', {
        name,
        email,
      })
      onLogin(res.data)
    } catch (err) {
      setError('Something went wrong. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#0a0a0a] flex items-center justify-center px-4">
      {/* Background grid */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:50px_50px]" />

      <div className="relative w-full max-w-md">
        {/* Top accent line */}
        <div className="h-px bg-gradient-to-r from-transparent via-blue-500 to-transparent mb-8" />

        {/* Card */}
        <div className="bg-[#111111] border border-white/10 rounded-2xl p-8 shadow-2xl">

          {/* Brand */}
          <div className="mb-8">
            <div className="flex items-center gap-2 mb-1">
              <div className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
              <span className="text-blue-500 text-xs font-medium tracking-widest uppercase">
                AI Suite
              </span>
            </div>
            <h1 className="text-white text-3xl font-bold tracking-tight">
              FlowZint
            </h1>
            <p className="text-white/40 text-sm mt-1">
              Your intelligent commerce assistant
            </p>
          </div>

          {/* Fields */}
          <div className="space-y-4 mb-6">
            <div>
              <label className="text-white/50 text-xs font-medium tracking-wider uppercase mb-2 block">
                Full Name
              </label>
              <input
                type="text"
                value={name}
                onChange={e => setName(e.target.value)}
                placeholder="Rahul Sharma"
                className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-white/20 text-sm focus:outline-none focus:border-blue-500/50 focus:bg-white/8 transition-all duration-200"
              />
            </div>

            <div>
              <label className="text-white/50 text-xs font-medium tracking-wider uppercase mb-2 block">
                Email Address
              </label>
              <input
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="rahul@example.com"
                onKeyDown={e => e.key === 'Enter' && handleSubmit()}
                className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-white/20 text-sm focus:outline-none focus:border-blue-500/50 focus:bg-white/8 transition-all duration-200"
              />
            </div>
          </div>

          {/* Error */}
          {error && (
            <p className="text-red-400 text-xs mb-4 flex items-center gap-2">
              <span className="w-1 h-1 rounded-full bg-red-400 inline-block" />
              {error}
            </p>
          )}

          {/* Button */}
          <button
            onClick={handleSubmit}
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-500 disabled:bg-blue-600/40 text-white font-medium py-3 rounded-lg text-sm transition-all duration-200 flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Connecting...
              </>
            ) : (
              'Enter Platform →'
            )}
          </button>
        </div>

        {/* Bottom accent line */}
        <div className="h-px bg-gradient-to-r from-transparent via-blue-500/30 to-transparent mt-8" />
      </div>
    </div>
  )
}