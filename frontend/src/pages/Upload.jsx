import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { uploadFile } from '../api'
import FileUploader from '../components/FileUploader'

export default function Upload() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  const handleUpload = async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    try {
      const report = await uploadFile(file)
      navigate(`/report/${report.id}`)
    } catch (e) {
      setError(e.message)
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-6">
      <div className="w-full max-w-2xl">
        <div className="mb-10">
          <h1 className="text-4xl font-bold text-white tracking-tight">
            Code<span className="text-indigo-400">Checkr</span>
          </h1>
          <p className="text-slate-400 mt-2">
            Upload a source file to get instant static analysis feedback before submitting.
          </p>
        </div>

        <FileUploader file={file} onFileSelect={setFile} />

        {error && (
          <p className="mt-4 text-red-400 text-sm bg-red-950/30 border border-red-500/30 rounded-lg px-4 py-2">
            {error}
          </p>
        )}

        <button
          onClick={handleUpload}
          disabled={!file || loading}
          className="mt-5 w-full py-3 px-6 bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-700 disabled:text-slate-500 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
        >
          {loading ? 'Analyzing...' : 'Analyze Code'}
        </button>

        <p className="text-center mt-5">
          <Link to="/history" className="text-slate-400 hover:text-white text-sm transition-colors">
            View past reports →
          </Link>
        </p>
      </div>
    </div>
  )
}
