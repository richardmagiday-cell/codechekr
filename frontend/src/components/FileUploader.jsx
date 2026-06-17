import { useRef, useState } from 'react'

const LANG_ICON = { py: '🐍', java: '☕', c: '⚙️' }

export default function FileUploader({ file, onFileSelect }) {
  const inputRef = useRef(null)
  const [dragOver, setDragOver] = useState(false)

  const handle = (f) => { if (f) onFileSelect(f) }

  const ext = file?.name?.split('.').pop()?.toLowerCase()

  return (
    <div
      onClick={() => inputRef.current.click()}
      onDrop={(e) => { e.preventDefault(); setDragOver(false); handle(e.dataTransfer.files[0]) }}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      className={`border-2 border-dashed rounded-xl p-14 text-center cursor-pointer transition-all select-none ${
        dragOver
          ? 'border-indigo-500 bg-indigo-950/20'
          : file
            ? 'border-indigo-600/60 bg-slate-800/60'
            : 'border-slate-600 hover:border-slate-500 bg-slate-800/30'
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".py,.java,.c"
        onChange={(e) => handle(e.target.files[0])}
        className="hidden"
      />
      {file ? (
        <>
          <p className="text-4xl mb-3">{LANG_ICON[ext] ?? '📄'}</p>
          <p className="text-white font-semibold text-lg">{file.name}</p>
          <p className="text-slate-400 text-sm mt-1">
            {(file.size / 1024).toFixed(1)} KB — click or drop to change
          </p>
        </>
      ) : (
        <>
          <p className="text-4xl mb-4 opacity-60">⬆️</p>
          <p className="text-white font-medium">Drop your source file here</p>
          <p className="text-slate-400 text-sm mt-1">or click to browse</p>
          <p className="text-slate-600 text-xs mt-4">Supports .py · .java · .c</p>
        </>
      )}
    </div>
  )
}
