import { Link, useNavigate } from 'react-router-dom'
import { KeyRound, Wallet, Backpack, Smartphone, Milk, Search } from 'lucide-react'
import './Shelf.css'

const items = [
  { name: 'keys', Icon: KeyRound, color: '#7cc4ff' },
  { name: 'wallet', Icon: Wallet, color: '#ffd84d' },
  { name: 'backpack', Icon: Backpack, color: '#ff7f6e' },
  { name: 'phone', Icon: Smartphone, color: '#7ee2a0' },
  { name: 'bottle', Icon: Milk, color: '#c4a7ff' },
]

const Shelf = () => {
  const navigate = useNavigate()

  const handleSearch = (event) => {
    event.preventDefault() // stops the page from reloading
    const query = new FormData(event.target).get('q').trim()
    if (query) navigate(`/browse?q=${encodeURIComponent(query)}`)
  }

  return (
    <section className="shelf">
      <div className="shelf-head">
        <h2>lost & found shelf</h2>
        <Link to="/browse">→ all here!</Link>
      </div>

      <div className="shelf-grid">
        {items.map(({ name, Icon, color }) => (
          <Link
            key={name}
            to={`/browse?category=${name}`}
            className="shelf-item"
            style={{ borderColor: color, color }}
          >
            <Icon size={22} />
            <span>{name}</span>
          </Link>
        ))}

        <div className="shelf-item shelf-count">
          <strong>+Many</strong>
          <span>More</span>
        </div>
      </div>

      <form className="shelf-search" onSubmit={handleSearch}>
        <Search size={16} aria-hidden="true" />
        <input name="q" aria-label="Search items" placeholder="Try “blue umbrella”" />
        <button type="submit">Go</button>
      </form>
    </section>
  )
}

export default Shelf