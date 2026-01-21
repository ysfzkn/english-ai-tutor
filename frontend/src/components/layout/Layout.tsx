import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import Header from './Header'

/** Main application layout with sidebar navigation */
export default function Layout() {
  return (
    <div className="min-h-screen bg-gradient-subtle">
      <Sidebar />
      <div className="lg:pl-72">
        <Header />
        <main className="py-6 px-4 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
