import { Link, NavLink } from 'react-router-dom'
import logo from '../assets/logo.png'
import './Header.css'
import { User } from 'lucide-react'
const Header = () => {
  const isLoggedIn = false
  return (
    <header className="site-header">
      <div className="header-top">
        <Link to="/" className="brand">
          <img className="brand-logo" src={logo} alt="" width="54" height="54" />
          <span className="brand-copy">
            <span className="brand-name">ReFind</span>
            <span className="brand-tagline">LOST • FOUND • REUNITED</span>
          </span>
        </Link>

        {isLoggedIn ? (
        <Link to="/profile" className="profile-button" aria-label="Your profile">
          <User size={20} /> </Link> )
           : 
           (<Link to="/login" className="login-button">Log in</Link>)}

      </div>

      <nav className="main-nav" aria-label="Main navigation">
        <NavLink to="/">Home</NavLink>
        <NavLink to="/browse">Browse</NavLink>
        <NavLink to="/how-it-works">How it works</NavLink>
      </nav>
    </header>
  )
}

export default Header