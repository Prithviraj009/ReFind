import './Home.css';
import { Link } from 'react-router-dom';
import { Search, Package } from 'lucide-react'
import Shelf from '../components/Shelf';
const Home = () => {

  const points = [
  { text: 'No fees', color: '#7ee2a0' },
  { text: 'Verified handoffs', color: '#ffd84d' },
  { text: 'Kind humans', color: '#ff7f6e' },
]

  return( 
  <main className="page hero">

    <span className="hero-circle" aria-hidden="true">★ yay!</span>

    <p className="hero-badge">248 reunited this month</p>


    <h1 className="hero-title">
      Lost Something ?
      <span>
        Let's bring it back.
      </span>
    </h1>
    <p className="hero-text">
        Every lost item has a story. Help someone find theirs by
        reporting what you've lost or discovered.
    </p>

    <Link to="/report-lost" className="hero-btn hero-btn-lost">
        <Search size={18} /> I Lost Something
    </Link>

    <Link to="/report-found" className="hero-btn hero-btn-found">
        <Package size={18} /> I Found Something
    </Link>

    <Shelf/>

    <footer className="page footer">
      <ul className="footer-list">
        {points.map((point) => (
          <li key={point.text}>
            <span style={{ color: point.color }} aria-hidden="true">✦</span>
            {point.text}
          </li>
        ))}
      </ul>
    </footer>
  
  </main>);

}

export default Home
