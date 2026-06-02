import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import Topbar from './Topbar'

function AppShell() {
  return (
    <div className="min-h-screen bg-[var(--bg-primary)] text-slate-100">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(41,98,255,0.18),_transparent_26%),radial-gradient(circle_at_bottom_right,_rgba(20,184,166,0.10),_transparent_22%)]" />
      <div className="relative lg:grid lg:grid-cols-[280px_1fr]">
        <Sidebar />
        <div className="min-w-0 border-l border-white/6">
          <Topbar />
          <main className="px-4 py-5 sm:px-6 lg:px-8 lg:py-7">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  )
}

export default AppShell
