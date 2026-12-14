import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, EyeOff } from 'lucide-react'
import logo from '../assets/logo.png'
import './Login.css'

// replace with your real backend call later
const signupUser = async () => {
  throw new Error('Sign up is not connected to a server yet.')
}

const Signup = () => {
  const navigate = useNavigate()
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.target))
    const name = data.name.trim()
    setError('')

    if (!name) return setError('Please enter your name.')
    if (data.password !== data.confirm) return setError('Passwords do not match.')

    setLoading(true)
    try {
      await signupUser({ name, email: data.email, password: data.password })
      navigate('/login')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const type = showPassword ? 'text' : 'password'

  return (
    <main className="page login">
     

      <div className="login-card">
        <img src={logo} alt="" width="56" height="56" className="login-logo" />
        <h1>Join <span>ReFind.</span></h1>
        <p className="login-text">Create an account to report and track items.</p>

        <form onSubmit={handleSubmit}>
          <label htmlFor="name">Full name</label>
          <input id="name" name="name" autoComplete="name" required />

          <label htmlFor="email">Email</label>
          <input id="email" name="email" type="email" autoComplete="email" required />

          <label htmlFor="password">Password (at least 8 characters)</label>
          <div className="password-box">
            <input
              id="password"
              name="password"
              type={type}
              autoComplete="new-password"
              minLength={8}
              required
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>

          <label htmlFor="confirm">Confirm password</label>
          <input id="confirm" name="confirm" type={type} autoComplete="new-password" required />

          {error && <p className="login-error" role="alert">{error}</p>}

          <button type="submit" className="login-submit" disabled={loading}>
            {loading ? 'Creating account…' : 'Create account'}
          </button>
        </form>
         <br></br>
        <p className="login-signup">
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </div>
    </main>
  )
}

export default Signup