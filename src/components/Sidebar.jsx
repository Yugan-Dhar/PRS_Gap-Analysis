import {
  Boxes,
  CircleGauge,
  FileClock,
  FileSearch,
  FileText,
  FolderOpen,
  GitCompareArrows,
  HeartHandshake,
  LayoutGrid,
  Link2,
  Settings,
  ShieldCheck,
  Target,
  Users,
} from 'lucide-react'
import { NavLink } from 'react-router-dom'

const mainNav = [
  { label: 'Overview', icon: LayoutGrid, to: '/dashboard' },
  { label: 'Upload & Analyze', icon: FileSearch, to: '/dashboard' },
  { label: 'Requirement Explorer', icon: Boxes, to: '/standards' },
  { label: 'Standards Mapping', icon: GitCompareArrows, to: '/standards' },
  { label: 'Gap Analysis', icon: Target, to: '/reports' },
]

const manageNav = [
  { label: 'Documents', icon: FileText, to: '/projects' },
  { label: 'Projects', icon: FolderOpen, to: '/projects' },
  { label: 'Reports', icon: FileClock, to: '/reports' },
  { label: 'History', icon: CircleGauge, to: '/reports' },
]

const settingsNav = [
  { label: 'Integrations', icon: Link2, to: '/settings' },
  { label: 'Team', icon: Users, to: '/settings' },
  { label: 'Settings', icon: Settings, to: '/settings' },
]

function SidebarSection({ title, items }) {
  return (
    <div className="space-y-2">
      <p className="px-3 text-[11px] font-semibold uppercase tracking-[0.2em] text-slate-500">
        {title}
      </p>
      <div className="space-y-1.5">
        {items.map(({ label, icon: Icon, to }) => (
          <NavLink
            key={`${title}-${label}`}
            to={to}
            className={({ isActive }) =>
              `group flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition ${
                isActive
                  ? 'bg-[linear-gradient(135deg,rgba(37,99,235,0.30),rgba(29,78,216,0.15))] text-white shadow-[inset_0_0_0_1px_rgba(96,165,250,0.12)]'
                  : 'text-slate-300 hover:bg-white/5 hover:text-white'
              }`
            }
          >
            <Icon className="h-4 w-4 text-slate-400 transition group-hover:text-sky-300" />
            <span>{label}</span>
          </NavLink>
        ))}
      </div>
    </div>
  )
}

function Sidebar() {
  return (
    <aside className="border-b border-white/6 bg-[linear-gradient(180deg,rgba(5,12,31,0.96),rgba(5,12,31,0.82))] lg:min-h-screen lg:border-b-0">
      <div className="sticky top-0 flex h-full flex-col px-4 py-5 sm:px-5">
        <div className="flex items-center gap-3 rounded-3xl border border-white/8 bg-white/4 px-4 py-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[linear-gradient(180deg,#1d4ed8,#0f172a)] shadow-[0_10px_30px_rgba(37,99,235,0.25)]">
            <ShieldCheck className="h-6 w-6 text-sky-100" />
          </div>
          <div>
            <p className="text-lg font-semibold leading-5">PRS Compliance</p>
            <p className="text-lg font-semibold leading-5 text-slate-200">
              Intelligence Platform
            </p>
          </div>
        </div>

        <nav className="mt-8 space-y-7">
          <SidebarSection title="Analysis" items={mainNav} />
          <SidebarSection title="Manage" items={manageNav} />
          <SidebarSection title="Settings" items={settingsNav} />
        </nav>

        <div className="mt-8 lg:mt-auto">
          <div className="rounded-3xl border border-sky-500/15 bg-[linear-gradient(180deg,rgba(15,23,42,0.9),rgba(12,20,38,0.75))] p-4 shadow-[0_16px_60px_rgba(2,8,23,0.35)]">
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-lg font-semibold">Need Help?</p>
                <p className="mt-2 text-sm text-slate-400">
                  View documentation and onboarding guides.
                </p>
              </div>
              <HeartHandshake className="mt-1 h-5 w-5 text-sky-300" />
            </div>
            <button
              type="button"
              className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-sky-300 transition hover:text-sky-200"
            >
              View Documentation
            </button>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
