import { useEffect, useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { getReports, deleteReport } from '../api'

function scoreColor(score) {
  if (score >= 80) return 'text-green-400'
  if (score >= 60) return 'text-yellow-400'
  return 'text-red-400'
}

const LANG_BADGE = {
  python: 'bg-blue-900/60 text-blue-300',
  java:   'bg-orange-900/60 text-orange-300',
  c:      'bg-slate-700 text-slate-300',
}

export default function History() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    getReports().then(r => { setReports(r); setLoading(false) })
  }, [])

  const handleDelete = async (e, id) => {
    e.stopPropagation()
    await deleteReport(id)
    setReports(prev => prev.filter(r => r.id !== id))
  }

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center text-slate-400">Loading…</div>
  )

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-2xl font-bold text-white">Past Reports</h1>
          <Link
            to="/"
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-sm transition-colors"
          >
            + New Analysis
          </Link>
        </div>

        {reports.length === 0 ? (
          <div className="text-center py-20 text-slate-500 bg-slate-800 rounded-xl border border-slate-700">
            <p className="text-4xl mb-4">📂</p>
            <p>No reports yet.</p>
            <Link to="/" className="text-indigo-400 hover:text-indigo-300 mt-2 inline-block text-sm">
              Upload your first file →
            </Link>
          </div>
        ) : (
          <div className="bg-slate-800 rounded-xl overflow-hidden border border-slate-700">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left p-4 text-slate-400 font-medium text-sm">File</th>
                  <th className="text-left p-4 text-slate-400 font-medium text-sm">Language</th>
                  <th className="text-left p-4 text-slate-400 font-medium text-sm">Score</th>
                  <th className="text-left p-4 text-slate-400 font-medium text-sm">Complexity</th>
                  <th className="text-left p-4 text-slate-400 font-medium text-sm">Date</th>
                  <th className="p-4" />
                </tr>
              </thead>
              <tbody>
                {reports.map(r => (
                  <tr
                    key={r.id}
                    onClick={() => navigate(`/report/${r.id}`)}
                    className="border-b border-slate-700/50 hover:bg-slate-700/40 cursor-pointer transition-colors last:border-0"
                  >
                    <td className="p-4 text-white font-medium max-w-[200px] truncate">{r.filename}</td>
                    <td className="p-4">
                      <span className={`px-2 py-0.5 rounded text-xs font-medium ${LANG_BADGE[r.language] ?? 'bg-slate-700 text-slate-300'}`}>
                        {r.language}
                      </span>
                    </td>
                    <td className={`p-4 font-bold text-lg ${scoreColor(r.score)}`}>{r.score}</td>
                    <td className="p-4 text-slate-300 font-mono text-sm">{r.complexity}</td>
                    <td className="p-4 text-slate-400 text-sm whitespace-nowrap">
                      {new Date(r.uploaded_at).toLocaleDateString()}
                    </td>
                    <td className="p-4">
                      <button
                        onClick={e => handleDelete(e, r.id)}
                        className="text-slate-600 hover:text-red-400 text-xs transition-colors px-2 py-1 rounded hover:bg-red-950/20"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
