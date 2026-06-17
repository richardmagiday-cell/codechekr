const BASE = 'http://localhost:8000'

export async function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${BASE}/upload`, { method: 'POST', body: form })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || 'Upload failed')
  }
  return res.json()
}

export async function getReport(id) {
  const res = await fetch(`${BASE}/reports/${id}`)
  if (!res.ok) throw new Error('Report not found')
  return res.json()
}

export async function getReports() {
  const res = await fetch(`${BASE}/reports`)
  if (!res.ok) throw new Error('Failed to fetch reports')
  return res.json()
}

export async function deleteReport(id) {
  const res = await fetch(`${BASE}/reports/${id}`, { method: 'DELETE' })
  if (!res.ok) throw new Error('Failed to delete report')
  return res.json()
}
