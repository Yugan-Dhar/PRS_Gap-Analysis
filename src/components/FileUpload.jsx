import { UploadCloud } from 'lucide-react'
import { useRef } from 'react'
import { useDocumentStore } from '../store/documentStore'

const MAX_FILE_SIZE = 100 * 1024 * 1024

function FileUpload() {
  const inputRef = useRef(null)
  const uploading = useDocumentStore((state) => state.uploading)
  const uploadError = useDocumentStore((state) => state.uploadError)
  const validationError = useDocumentStore((state) => state.validationError)
  const clearErrors = useDocumentStore((state) => state.clearErrors)
  const setValidationError = useDocumentStore(
    (state) => state.setValidationError,
  )
  const uploadDocument = useDocumentStore((state) => state.uploadDocument)

  const handleFile = (file) => {
    if (!file || uploading) {
      return
    }

    const normalizedName = file.name.toLowerCase()

    if (!normalizedName.endsWith('.pdf')) {
      setValidationError('Unsupported file type')
      return
    }

    if (file.size > MAX_FILE_SIZE) {
      setValidationError('File too large')
      return
    }

    clearErrors()
    uploadDocument(file)
  }

  const handleDrop = (event) => {
    event.preventDefault()

    if (uploading) {
      return
    }

    const [file] = event.dataTransfer.files
    handleFile(file)
  }

  const handleDragOver = (event) => {
    event.preventDefault()
  }

  const handleInputChange = (event) => {
    const [file] = event.target.files
    handleFile(file)
    event.target.value = ''
  }

  const handleSelectFile = () => {
    if (uploading) {
      return
    }

    clearErrors()
    inputRef.current?.click()
  }

  const errorMessage = validationError || uploadError

  return (
    <>
      <h2 className="text-2xl font-semibold text-white">Upload PRS Document</h2>
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,application/pdf"
        className="hidden"
        onChange={handleInputChange}
      />
      <div
        className={`mt-5 rounded-[28px] border border-dashed border-slate-600/70 bg-[linear-gradient(180deg,rgba(11,19,36,0.92),rgba(11,18,34,0.75))] px-6 py-12 text-center ${
          uploading ? 'cursor-not-allowed opacity-80' : ''
        }`}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
      >
        {uploading ? (
          <div className="py-10">
            <p className="text-2xl font-medium text-slate-100">Uploading...</p>
            <p className="mt-3 text-base text-slate-400">
              Processing your PDF and reading document metadata.
            </p>
          </div>
        ) : (
          <>
            <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-sky-500/10 text-sky-200 shadow-[0_0_0_12px_rgba(14,165,233,0.06)]">
              <UploadCloud className="h-10 w-10" />
            </div>
            <p className="mt-8 text-2xl font-medium text-slate-100">
              Drag &amp; drop your PRS document here
            </p>
            <p className="mt-2 text-lg text-slate-400">or</p>
            <button
              type="button"
              onClick={handleSelectFile}
              disabled={uploading}
              className="mt-6 inline-flex items-center rounded-2xl bg-[linear-gradient(135deg,#2563eb,#1d4ed8)] px-7 py-3 text-base font-semibold text-white shadow-[0_16px_40px_rgba(37,99,235,0.35)] transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-70 disabled:hover:brightness-100"
            >
              Select File
            </button>
          </>
        )}
      </div>
      {errorMessage ? (
        <p className="mt-4 text-sm font-medium text-rose-300">{errorMessage}</p>
      ) : null}
      <div className="mt-5 flex flex-wrap gap-x-8 gap-y-2 text-sm text-slate-400">
        <p>Supported formats: PDF</p>
        <p>Max file size: 100 MB</p>
      </div>
    </>
  )
}

export default FileUpload
