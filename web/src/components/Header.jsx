import { Link, NavLink } from 'react-router-dom'
import logo from '../assets/logo.png'
import './Header.css'

const Header = () => {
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

        <Link to="/login" className="login-button">Log in</Link>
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