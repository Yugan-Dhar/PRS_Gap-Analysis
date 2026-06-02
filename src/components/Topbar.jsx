import { Bell, ChevronDown, FolderKanban, Gauge, FileText, Settings2 } from 'lucide-react'
import { NavLink } from 'react-router-dom'

const topNavItems = [
  { label: 'Dashboard', icon: Gauge, to: '/dashboard' },
  { label: 'Standards', icon: FolderKanban, to: '/standards' },
  { label: 'Reports', icon: FileText, to: '/reports' },
  { label: 'Projects', icon: FolderKanban, to: '/projects' },
  { label: 'Settings', icon: Settings2, to: '/settings' },
]

function Topbar() {
  return (
    <header className="sticky top-0 z-20 border-b border-white/6 bg-[rgba(8,14,33,0.82)] backdrop-blur-xl">
      <div className="flex flex-col gap-4 px-4 py-4 sm:px-6 lg:flex-row lg:items-center lg:justify-between lg:px-8">
        <nav className="flex items-center gap-2 overflow-x-auto">
          {topNavItems.map(({ label, icon: Icon, to }) => (
            <NavLink
              key={label}
              to={to}
              className={({ isActive }) =>
                `inline-flex min-w-max items-center gap-2 rounded-full px-4 py-2 text-sm font-medium transition ${
                  isActive
                    ? 'bg-sky-500/15 text-sky-300 shadow-[inset_0_-2px_0_0_rgba(59,130,246,0.9)]'
                    : 'text-slate-300 hover:bg-white/5 hover:text-white'
                }`
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center justify-between gap-4 sm:justify-end">
          <button
            type="button"
            className="relative inline-flex h-11 w-11 items-center justify-center rounded-full border border-white/8 bg-white/4 text-slate-200 transition hover:bg-white/8"
          >
            <Bell className="h-5 w-5" />
            <span className="absolute right-2 top-2 h-2.5 w-2.5 rounded-full bg-sky-400 shadow-[0_0_0_4px_rgba(56,189,248,0.18)]" />
          </button>
          <button
            type="button"
            className="inline-flex items-center gap-3 rounded-full border border-white/8 bg-white/4 px-2 py-1.5 text-sm font-semibold text-slate-100 transition hover:bg-white/8"
          >
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-[linear-gradient(180deg,#334155,#0f172a)]">
              AD
            </span>
            <ChevronDown className="mr-1 h-4 w-4 text-slate-400" />
          </button>
        </div>
      </div>
    </header>
  )
}

export default Topbar
