import './App.css'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Home from './pages/Home'
import Login from './pages/Login'
import Browse from './pages/Browse'
import HowItWorks from './pages/HowItWorks'
import Layout from './components/Layout'
import Signup from './pages/Signup'
function App() {
  return (
    <>
      <BrowserRouter>
        <Routes>
        
        {/* no header here */}
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        
        {/* pages with header */}
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/browse" element={<Browse />} />
          <Route path="/how-it-works" element={<HowItWorks />} />
          
          <Route path="*" element={<main className="page"><h1>Page not found</h1></main>} />
        </Route>
      </Routes>
    </BrowserRouter>
    </>
  )
}

export default App
