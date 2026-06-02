import { BellRing, PlugZap, ShieldEllipsis, Users2 } from 'lucide-react'

const settingsGroups = [
  {
    title: 'Integrations',
    description: 'API endpoints, authentication providers, and external report sinks.',
    icon: PlugZap,
  },
  {
    title: 'Team Access',
    description: 'Role-based access controls for analysts, reviewers, and administrators.',
    icon: Users2,
  },
  {
    title: 'Notification Rules',
    description: 'Assessment completion alerts, digest cadence, and escalation routing.',
    icon: BellRing,
  },
  {
    title: 'Security Defaults',
    description: 'Session policy, audit logging, and document retention preferences.',
    icon: ShieldEllipsis,
  },
]

function SettingsPage() {
  return (
    <div className="space-y-5">
      <section className="rounded-[28px] border border-white/8 bg-[linear-gradient(135deg,rgba(12,23,47,0.96),rgba(7,15,31,0.92))] p-6 sm:p-8">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sky-300">
          Settings
        </p>
        <h1 className="mt-4 text-3xl font-semibold text-white sm:text-4xl">
          Configure the operational side of your compliance workspace
        </h1>
        <p className="mt-4 max-w-3xl text-lg leading-8 text-slate-300">
          This static foundation is ready for environment setup, integrations,
          role management, and tenant-wide preferences.
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {settingsGroups.map(({ title, description, icon: Icon }) => (
          <article
            key={title}
            className="rounded-[24px] border border-white/7 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-5"
          >
            <Icon className="h-6 w-6 text-sky-300" />
            <h2 className="mt-5 text-xl font-semibold text-white">{title}</h2>
            <p className="mt-3 text-sm leading-7 text-slate-400">{description}</p>
          </article>
        ))}
      </section>
    </div>
  )
}

export default SettingsPage
