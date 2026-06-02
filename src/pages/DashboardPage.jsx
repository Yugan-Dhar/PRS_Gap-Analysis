import {
  ArrowRight,
  CheckCircle2,
  Shield,
  ShieldCheck,
  Waypoints,
} from 'lucide-react'
import { Cell, Pie, PieChart, ResponsiveContainer } from 'recharts'
import DocumentDetails from '../components/DocumentDetails'
import FileUpload from '../components/FileUpload'
import { useAssessmentStore } from '../store/assessmentStore'
import { useDocumentStore } from '../store/documentStore'

const coverageCards = [
  {
    label: 'ITSAR Coverage',
    value: '72%',
    status: 'Good',
    statusColor: 'text-emerald-400',
    barColor: 'from-sky-400 to-blue-500',
    covered: '897 / 1,247',
  },
  {
    label: 'IEC 62443 Coverage',
    value: '61%',
    status: 'Moderate',
    statusColor: 'text-violet-400',
    barColor: 'from-fuchsia-400 to-violet-500',
    covered: '642 / 1,047',
  },
  {
    label: 'CRA Readiness',
    value: 'Medium',
    status: '56%',
    statusColor: 'text-amber-400',
    barColor: 'from-amber-300 to-orange-400',
    covered: '582 / 1,047',
  },
  {
    label: 'OWASP Alignment',
    value: '78%',
    status: 'Good',
    statusColor: 'text-emerald-400',
    barColor: 'from-green-300 to-emerald-400',
    covered: '942 / 1,203',
  },
]

const donutData = [
  { name: 'Covered', value: 68, color: '#3b82f6' },
  { name: 'Remaining', value: 32, color: '#1e3a8a' },
]

function SummaryDonut() {
  return (
    <div className="relative h-44 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={donutData}
            dataKey="value"
            innerRadius={54}
            outerRadius={74}
            stroke="none"
            startAngle={90}
            endAngle={-270}
            paddingAngle={2}
          >
            {donutData.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Pie>
        </PieChart>
      </ResponsiveContainer>
      <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="text-4xl font-semibold text-white">68%</span>
        <span className="mt-1 text-sm text-slate-400">Overall Score</span>
      </div>
    </div>
  )
}

function CoverageCard({ card }) {
  return (
    <article className="rounded-3xl border border-white/7 bg-white/[0.03] p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.02)]">
      <p className="text-sm text-slate-300">{card.label}</p>
      <p className="mt-4 text-4xl font-semibold text-white">{card.value}</p>
      <p className={`mt-2 text-sm font-medium ${card.statusColor}`}>{card.status}</p>
      <div className="mt-5 h-3 overflow-hidden rounded-full bg-slate-800">
        <div
          className={`h-full w-2/3 rounded-full bg-gradient-to-r ${card.barColor}`}
        />
      </div>
      <p className="mt-4 text-sm text-slate-400">Requirements Covered</p>
      <p className="mt-1 text-xl font-medium text-slate-100">{card.covered}</p>
    </article>
  )
}

function DashboardPage() {
  const documentDetails = useDocumentStore((state) => state.documentDetails)
  const generateAssessment = useAssessmentStore(
    (state) => state.generateAssessment,
  )
  const hasDocument = Boolean(documentDetails?.documentId)

  const handleGenerateAssessment = () => {
    if (!documentDetails?.documentId) {
      return
    }

    generateAssessment(documentDetails.documentId)
  }

  return (
    <div className="space-y-4 lg:space-y-5">
      <section className="relative overflow-hidden rounded-[28px] border border-white/8 bg-[linear-gradient(135deg,rgba(11,22,49,0.96),rgba(9,16,34,0.92))] px-6 py-8 shadow-[0_24px_80px_rgba(2,8,23,0.38)] sm:px-8 lg:min-h-[210px]">
        <div className="relative z-10 max-w-2xl">
          <p className="inline-flex items-center gap-2 rounded-full border border-sky-400/20 bg-sky-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-sky-300">
            <ShieldCheck className="h-3.5 w-3.5" />
            Compliance intelligence
          </p>
          <h1 className="mt-5 text-3xl font-semibold tracking-tight text-white sm:text-5xl">
            Cybersecurity Requirement Analysis
          </h1>
          <p className="mt-4 max-w-xl text-base leading-8 text-slate-300 sm:text-xl">
            Analyze Product Requirement Specifications against ITSAR, IEC 62443,
            CRA, and global cybersecurity standards.
          </p>
        </div>

        <div className="pointer-events-none absolute inset-y-0 right-0 hidden w-[48%] lg:block">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_50%,rgba(37,99,235,0.25),transparent_36%),radial-gradient(circle_at_70%_80%,rgba(59,130,246,0.20),transparent_28%)]" />
          <div className="absolute inset-x-8 bottom-0 h-32 bg-[linear-gradient(90deg,transparent,rgba(37,99,235,0.35),transparent)] blur-3xl" />
          <div className="absolute right-16 top-8 flex h-36 w-36 items-center justify-center rounded-[32px] border border-sky-400/20 bg-[linear-gradient(180deg,rgba(37,99,235,0.35),rgba(14,23,43,0.12))] shadow-[0_24px_80px_rgba(37,99,235,0.28)]">
            <Shield className="h-20 w-20 text-sky-200" strokeWidth={1.6} />
          </div>
        </div>
      </section>

      <section className="grid gap-4 xl:grid-cols-[1.1fr_0.95fr]">
        <article className="rounded-[28px] border border-white/8 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-5 shadow-[0_20px_70px_rgba(2,8,23,0.30)] sm:p-6">
          <FileUpload />
        </article>

        <article className="rounded-[28px] border border-white/8 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-5 shadow-[0_20px_70px_rgba(2,8,23,0.30)] sm:p-6">
          <DocumentDetails />
        </article>
      </section>

      <button
        type="button"
        onClick={handleGenerateAssessment}
        disabled={!hasDocument}
        className="group flex w-full items-center justify-center gap-3 rounded-[22px] bg-[linear-gradient(90deg,#1d4ed8,#3b82f6)] px-6 py-5 text-lg font-semibold text-white shadow-[0_18px_50px_rgba(37,99,235,0.28)] transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:brightness-100"
      >
        <Waypoints className="h-5 w-5" />
        Generate Compliance Assessment
        <ArrowRight className="ml-auto h-5 w-5 transition group-hover:translate-x-1" />
      </button>

      <section className="rounded-[28px] border border-white/8 bg-[linear-gradient(180deg,rgba(14,24,45,0.94),rgba(10,17,33,0.92))] p-5 shadow-[0_20px_70px_rgba(2,8,23,0.30)] sm:p-6">
        <h2 className="text-2xl font-semibold text-white">Analysis Summary (Preview)</h2>
        <div className="mt-5 grid gap-4 xl:grid-cols-[0.92fr_1fr_1fr_1fr_1fr]">
          <article className="rounded-3xl border border-white/7 bg-white/[0.03] p-5">
            <p className="text-sm text-slate-300">Overall Compliance Coverage</p>
            <SummaryDonut />
          </article>
          {coverageCards.map((card) => (
            <CoverageCard key={card.label} card={card} />
          ))}
        </div>
      </section>

      <section className="rounded-[24px] border border-sky-500/10 bg-[linear-gradient(180deg,rgba(17,32,63,0.92),rgba(11,21,41,0.88))] px-5 py-4 shadow-[0_16px_40px_rgba(15,23,42,0.28)]">
        <div className="flex items-start gap-3 text-slate-200">
          <CheckCircle2 className="mt-0.5 h-5 w-5 flex-none text-sky-300" />
          <p className="text-sm leading-7 text-slate-300 sm:text-base">
            Your analysis is ready. Click &apos;Generate Compliance Assessment&apos;
            to view detailed results.
          </p>
        </div>
      </section>
    </div>
  )
}

export default DashboardPage
