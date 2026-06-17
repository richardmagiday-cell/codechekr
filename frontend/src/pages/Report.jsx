import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getReport } from '../api'
import MetricCard from '../components/MetricCard'
import WarningList from '../components/WarningList'
import ScoreGauge from '../components/ScoreGauge'

const LANG_BADGE = {
  python: 'bg-blue-900/60 text-blue-300 border-blue-700',
  java:   'bg-orange-900/60 text-orange-300 border-orange-700',
  c:      'bg-slate-700 text-slate-300 border-slate-600',
}

export default function Report() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    getReport(id).then(setReport).catch(e => setError(e.message))
  }, [id])

  if (error) return (
    <div className="min-h-screen flex items-center justify-center text-red-400">{error}</div>
  )
  if (!report) return (
    <div className="min-h-screen flex items-center justify-center text-slate-400">Loading…</div>
  )

  const { metrics, warnings, complexity, score, filename, language, uploaded_at } = report

  const sortedWarnings = [...warnings].sort((a, b) => {
    const order = { high: 0, medium: 1, low: 2 }
    return (order[a.severity] ?? 3) - (order[b.severity] ?? 3)
  })

  const metrics_display = [
    { label: 'Lines', value: metrics.line_count },
    { label: 'Functions', value: metrics.function_count },
    { label: 'Loops', value: metrics.loop_count },
    { label: 'Conditionals', value: metrics.conditional_count },
    { label: 'Imports', value: metrics.import_count },
    { label: 'Comment Lines', value: metrics.comment_lines },
    { label: 'Blank Lines', value: metrics.blank_lines },
    ...(metrics.class_count > 0 ? [{ label: 'Classes', value: metrics.class_count }] : []),
  ]

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-4xl mx-auto">
        <button
          onClick={() => navigate(-1)}
          className="text-slate-400 hover:text-white mb-6 flex items-center gap-1 transition-colors text-sm"
        >
          ← Back
        </button>

        <div className="flex items-start justify-between gap-4 mb-8">
          <div>
            <h1 className="text-2xl font-bold text-white break-all">{filename}</h1>
            <div className="flex flex-wrap items-center gap-3 mt-2">
              <span className={`px-2 py-0.5 rounded border text-xs font-medium ${LANG_BADGE[language] ?? 'bg-slate-700 text-slate-300 border-slate-600'}`}>
                {language}
              </span>
              <span className="text-slate-500 text-sm font-mono">
                Complexity: <span className="text-slate-300">{complexity}</span>
              </span>
              <span className="text-slate-500 text-sm">
                {new Date(uploaded_at).toLocaleString()}
              </span>
            </div>
          </div>
          <ScoreGauge score={score} />
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
          {metrics_display.map(({ label, value }) => (
            <MetricCard key={label} label={label} value={value} />
          ))}
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white mb-4">
            Warnings
            {warnings.length > 0 && (
              <span className="ml-2 text-sm font-normal text-slate-400">
                ({warnings.length})
              </span>
            )}
          </h2>
          <WarningList warnings={sortedWarnings} />
        </div>
      </div>
    </div>
  )
}
