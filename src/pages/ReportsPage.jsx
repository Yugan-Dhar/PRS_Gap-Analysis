import { BarChart3, Download, FileSpreadsheet, Presentation, Sparkles } from 'lucide-react'

const reports = [
  { title: 'Executive Summary', icon: Presentation, detail: 'Board-ready compliance overview and risk posture.' },
  { title: 'Detailed Gap Report', icon: FileSpreadsheet, detail: 'Requirement-level findings with affected controls.' },
  { title: 'Trend Dashboard', icon: BarChart3, detail: 'Track improvements across projects and document versions.' },
]

function ReportsPage() {
  return (
    <div className="space-y-5">
      <section className="rounded-[28px] border border-white/8 bg-[linear-gradient(135deg,rgba(12,23,47,0.96),rgba(7,15,31,0.92))] p-6 sm:p-8">
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-sky-300">
          Reports
        </p>
        <h1 className="mt-4 text-3xl font-semibold text-white sm:text-4xl">
          Package compliance insights into polished report experiences
        </h1>
        <p className="mt-4 max-w-3xl text-lg leading-8 text-slate-300">
          This page is ready for export actions, historical comparisons, and
          sharable summaries once backend data is connected.
        </p>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        {reports.map(({ title, icon: Icon, detail }) => (
          <article
            key={title}
            className="rounded-[24px] border border-white/7 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-5"
          >
            <Icon className="h-6 w-6 text-sky-300" />
            <h2 className="mt-5 text-xl font-semibold text-white">{title}</h2>
            <p className="mt-3 text-sm leading-7 text-slate-400">{detail}</p>
            <button
              type="button"
              className="mt-6 inline-flex items-center gap-2 rounded-2xl border border-white/8 px-4 py-2 text-sm font-semibold text-slate-100"
            >
              <Download className="h-4 w-4" />
              Export Placeholder
            </button>
          </article>
        ))}
      </section>

      <article className="rounded-[24px] border border-sky-500/12 bg-sky-500/5 p-6">
        <div className="flex items-center gap-3">
          <Sparkles className="h-5 w-5 text-sky-300" />
          <h2 className="text-xl font-semibold text-white">What comes next</h2>
        </div>
        <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-300">
          We can wire this page to live assessment data, add downloadable PDF and
          XLSX actions, and build report filtering by project, standard, and
          analysis date.
        </p>
      </article>
    </div>
  )
}

export default ReportsPage
