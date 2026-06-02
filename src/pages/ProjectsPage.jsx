import { CalendarClock, FolderGit2, Layers2, Plus } from 'lucide-react'

const projectCards = [
  { name: 'LAN Switch PRS', status: 'Active', detail: 'Latest upload analyzed 19 May 2025', icon: FolderGit2 },
  { name: 'Gateway Security Review', status: 'Queued', detail: 'Waiting for requirements extraction', icon: Layers2 },
  { name: 'Router Platform Refresh', status: 'Draft', detail: 'Workspace prepared for new PRS upload', icon: CalendarClock },
]

function ProjectsPage() {
  return (
    <div className="space-y-5">
      <section className="flex flex-col gap-4 rounded-[28px] border border-white/8 bg-[linear-gradient(135deg,rgba(12,23,47,0.96),rgba(7,15,31,0.92))] p-6 sm:flex-row sm:items-end sm:justify-between sm:p-8">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sky-300">
            Projects
          </p>
          <h1 className="mt-4 text-3xl font-semibold text-white sm:text-4xl">
            Organize PRS analyses by product, team, and release train
          </h1>
        </div>
        <button
          type="button"
          className="inline-flex items-center justify-center gap-2 rounded-2xl bg-[linear-gradient(135deg,#2563eb,#1d4ed8)] px-5 py-3 text-sm font-semibold text-white"
        >
          <Plus className="h-4 w-4" />
          New Project
        </button>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        {projectCards.map(({ name, status, detail, icon: Icon }) => (
          <article
            key={name}
            className="rounded-[24px] border border-white/7 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-5"
          >
            <div className="flex items-center justify-between gap-4">
              <Icon className="h-6 w-6 text-sky-300" />
              <span className="rounded-full border border-white/8 bg-white/[0.03] px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-slate-300">
                {status}
              </span>
            </div>
            <h2 className="mt-5 text-xl font-semibold text-white">{name}</h2>
            <p className="mt-3 text-sm leading-7 text-slate-400">{detail}</p>
          </article>
        ))}
      </section>
    </div>
  )
}

export default ProjectsPage
