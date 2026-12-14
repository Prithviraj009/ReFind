
import Header from './Header'
import { Outlet } from 'react-router-dom'
import BottomNav from './BottomNav'

const Layout = () => {
  return (
    <div>
      <Header/>
      <Outlet/>
      <BottomNav/>
    </div>
  )
}

export default Layout
