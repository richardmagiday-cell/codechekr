function scoreStyle(score) {
  if (score >= 80) return { border: 'border-green-500', text: 'text-green-400', label: score >= 90 ? 'Excellent' : 'Good' }
  if (score >= 60) return { border: 'border-yellow-500', text: 'text-yellow-400', label: 'Fair' }
  if (score >= 40) return { border: 'border-orange-500', text: 'text-orange-400', label: 'Needs Work' }
  return { border: 'border-red-500', text: 'text-red-400', label: 'Poor' }
}

export default function ScoreGauge({ score }) {
  const { border, text, label } = scoreStyle(score)
  return (
    <div className={`border-4 ${border} rounded-full w-24 h-24 flex flex-col items-center justify-center shrink-0`}>
      <span className={`text-2xl font-bold ${text}`}>{score}</span>
      <span className="text-slate-400 text-xs">{label}</span>
    </div>
  )
}
