
import { Link, NavLink } from 'react-router-dom'
import { House, Compass, Plus } from 'lucide-react'
import './BottomNav.css'

const BottomNav = () => {
  return (
 <nav className="bottom-nav" aria-label="Bottom navigation">

      <NavLink to="/"><House size={18} />Home</NavLink>

      <Link to="/report" className="add-button" aria-label="Report an item">
        <Plus size={20} />
      </Link>

      <NavLink to="/browse"><Compass size={18} />Browse</NavLink>
     
    </nav>
  )
}

export default BottomNav
