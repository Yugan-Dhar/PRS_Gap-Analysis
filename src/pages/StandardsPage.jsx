import { ArrowUpRight, Blocks, FileSearch, ShieldAlert } from 'lucide-react'

const standards = [
  {
    title: 'ITSAR Mapping',
    description: 'Cross-reference extracted requirements with transport-sector controls and profile compliance hot spots.',
    progress: '72%',
  },
  {
    title: 'IEC 62443 Control Coverage',
    description: 'Trace technical and process requirements against product security lifecycle expectations.',
    progress: '61%',
  },
  {
    title: 'CRA Readiness View',
    description: 'Preview regulatory evidence gaps before generating a formal readiness report.',
    progress: '56%',
  },
]

function StandardsPage() {
  return (
    <div className="space-y-5">
      <section className="rounded-[28px] border border-white/8 bg-[linear-gradient(135deg,rgba(12,23,47,0.96),rgba(7,15,31,0.92))] p-6 sm:p-8">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sky-300">
          Standards Mapping
        </p>
        <h1 className="mt-4 text-3xl font-semibold text-white sm:text-4xl">
          Explore how product requirements align to global frameworks
        </h1>
        <p className="mt-4 max-w-3xl text-lg leading-8 text-slate-300">
          This static page sets up the information architecture for requirement
          explorer, standards mapping, and control traceability views.
        </p>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        {standards.map((item) => (
          <article
            key={item.title}
            className="rounded-[24px] border border-white/7 bg-white/[0.03] p-5"
          >
            <div className="flex items-center justify-between gap-4">
              <Blocks className="h-5 w-5 text-sky-300" />
              <span className="rounded-full bg-sky-500/10 px-3 py-1 text-xs font-semibold text-sky-300">
                {item.progress}
              </span>
            </div>
            <h2 className="mt-5 text-xl font-semibold text-white">{item.title}</h2>
            <p className="mt-3 text-sm leading-7 text-slate-400">{item.description}</p>
            <button
              type="button"
              className="mt-6 inline-flex items-center gap-2 text-sm font-semibold text-sky-300"
            >
              Open mapping workspace
              <ArrowUpRight className="h-4 w-4" />
            </button>
          </article>
        ))}
      </section>

      <section className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <article className="rounded-[24px] border border-white/7 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-6">
          <div className="flex items-center gap-3">
            <FileSearch className="h-5 w-5 text-sky-300" />
            <h2 className="text-xl font-semibold text-white">Requirement Explorer</h2>
          </div>
          <div className="mt-5 grid gap-3 sm:grid-cols-2">
            {['Network security', 'Identity & access', 'Logging & monitoring', 'Hardening'].map(
              (tag) => (
                <div
                  key={tag}
                  className="rounded-2xl border border-white/7 bg-white/[0.03] px-4 py-4 text-slate-200"
                >
                  {tag}
                </div>
              ),
            )}
          </div>
        </article>
        <article className="rounded-[24px] border border-amber-500/15 bg-amber-500/5 p-6">
          <div className="flex items-center gap-3">
            <ShieldAlert className="h-5 w-5 text-amber-300" />
            <h2 className="text-xl font-semibold text-white">Gap Focus</h2>
          </div>
          <p className="mt-4 text-sm leading-7 text-slate-300">
            Static placeholder for uncovered controls, evidence requests, and
            remediation tracking.
          </p>
        </article>
      </section>
    </div>
  )
}

export default StandardsPage
