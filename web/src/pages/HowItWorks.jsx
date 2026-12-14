import { Link } from 'react-router-dom'
import { Camera, Sparkles, HeartHandshake, Plus } from 'lucide-react'
import './HowItWorks.css'

const steps = [
  { title: 'Report', tag: 'upload!', Icon: Camera, color: '#ffd84d',
    text: 'Snap a photo & describe the item in 30 seconds.' },
  { title: 'Discover', tag: 'match?', Icon: Sparkles, color: '#7cc4ff',
    text: 'ReFind surfaces possible opposite-type matches.' },
  { title: 'Reunite', tag: 'hug!', Icon: HeartHandshake, color: '#7ee2a0',
    text: 'Chat, verify details & arrange pickup.' },
]

const HowItWorks = () => {
  return (
    <main className="page how">
      <div className="how-head">
        <h1>How it works</h1>
        <span>* super easy</span>
      </div>

      <ol className="step-list">
        {steps.map(({ title, tag, Icon, color, text }, index) => (
          <li key={title} className="step-card">
            <div className="step-icon" style={{ background: color }}>
              <Icon size={20} aria-hidden="true" />
            </div>
            <div>
              <p className="step-label">STEP {index + 1} <span>{tag}</span></p>
              <h2>{title}</h2>
              <p className="step-text">{text}</p>
            </div>
          </li>
        ))}
      </ol>

      <section className="cta">
        <span className="cta-stars" aria-hidden="true">★ ★</span>
        <h2>Spotted something lonely?</h2>
        <p>Pin it to the board. Someone is already looking for it.</p>
        <Link to="/report" className="cta-button">
          <Plus size={18} /> Report an item
        </Link>
        <small>Takes ~30 seconds • Photo optional</small>
      </section>
    </main>
  )
}

export default HowItWorks