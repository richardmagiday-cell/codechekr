const STYLES = {
  high:   'border-red-500/50 bg-red-950/30 text-red-300',
  medium: 'border-yellow-500/50 bg-yellow-950/30 text-yellow-300',
  low:    'border-blue-500/50 bg-blue-950/30 text-blue-300',
}

const BADGE = {
  high:   'bg-red-500/20 text-red-300',
  medium: 'bg-yellow-500/20 text-yellow-300',
  low:    'bg-blue-500/20 text-blue-300',
}

export default function WarningList({ warnings }) {
  if (warnings.length === 0) {
    return (
      <div className="text-center py-10 text-slate-500 bg-slate-800 rounded-xl border border-slate-700">
        <p className="text-3xl mb-2">✓</p>
        <p>No warnings — great job!</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {warnings.map((w, i) => (
        <div key={i} className={`border rounded-lg p-4 ${STYLES[w.severity] ?? STYLES.low}`}>
          <div className="flex items-start justify-between gap-3">
            <div className="flex-1 min-w-0">
              <p className="font-medium leading-snug">{w.message}</p>
              <p className="text-xs mt-1 opacity-50 font-mono">{w.type}</p>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              {w.line != null && (
                <span className="text-xs opacity-50">line {w.line}</span>
              )}
              <span className={`px-2 py-0.5 rounded text-xs font-semibold uppercase ${BADGE[w.severity]}`}>
                {w.severity}
              </span>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
