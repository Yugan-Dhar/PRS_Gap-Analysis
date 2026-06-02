import {
  FileBadge2,
  FileText,
  FolderSearch,
  GlobeLock,
  HardDrive,
  Layers3,
  Network,
} from 'lucide-react'
import { useDocumentStore } from '../store/documentStore'

const detailRows = [
  { label: 'Pages', key: 'pages', icon: FileText },
  { label: 'Sections Detected', key: 'sections', icon: Layers3 },
  {
    label: 'Requirements Extracted',
    key: 'requirementsExtracted',
    icon: FolderSearch,
  },
  {
    label: 'Protocols Identified',
    key: 'protocolsIdentified',
    icon: Network,
  },
  { label: 'Security Domains', key: 'securityDomains', icon: GlobeLock },
  { label: 'File Size', key: 'fileSize', icon: HardDrive },
]

function formatFileSize(bytes) {
  if (typeof bytes !== 'number' || Number.isNaN(bytes)) {
    return '0 B'
  }

  if (bytes < 1024) {
    return `${bytes} B`
  }

  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

function DocumentDetails() {
  const documentDetails = useDocumentStore((state) => state.documentDetails)

  return (
    <>
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-semibold text-white">Document Details</h2>
          {documentDetails ? (
            <div className="mt-5 flex items-center gap-4 rounded-3xl border border-white/7 bg-white/[0.03] px-4 py-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-violet-500/10 text-violet-300">
                <FileBadge2 className="h-7 w-7" />
              </div>
              <div className="min-w-0">
                <p className="truncate text-xl font-medium text-slate-100">
                  {documentDetails.filename}
                </p>
              </div>
              <span className="rounded-xl bg-emerald-500/15 px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-emerald-300">
                PDF
              </span>
            </div>
          ) : null}
        </div>
      </div>

      {documentDetails ? (
        <div className="mt-5 divide-y divide-white/6">
          {detailRows.map(({ label, key, icon: Icon }) => (
            <div key={label} className="flex items-center justify-between gap-4 py-4">
              <div className="flex items-center gap-3 text-slate-300">
                <Icon className="h-4 w-4 text-slate-500" />
                <span>{label}</span>
              </div>
              <span className="text-right text-lg font-medium text-slate-100">
                {key === 'fileSize'
                  ? formatFileSize(documentDetails[key])
                  : documentDetails[key]}
              </span>
            </div>
          ))}
        </div>
      ) : (
        <div className="mt-5 rounded-3xl border border-white/7 bg-white/[0.03] px-4 py-10 text-center text-base text-slate-400">
          No document uploaded yet.
        </div>
      )}
    </>
  )
}

export default DocumentDetails
