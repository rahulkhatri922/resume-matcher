import { useEffect, useState } from 'react'
import api from '../api/client'
import FileDrop from '../components/FileDrop.jsx'
import ResumeCard from '../components/ResumeCard.jsx'

export default function UploadPage() {
  const [parsed, setParsed] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [resumes, setResumes] = useState([])

  const loadResumes = () => {
    api.get('/resumes').then((r) => setResumes(r.data)).catch(() => {})
  }
  useEffect(loadResumes, [])

  const handleFile = async (file) => {
    setUploading(true)
    setError('')
    setParsed(null)
    const form = new FormData()
    form.append('file', file)
    try {
      const { data } = await api.post('/resumes/upload', form)
      setParsed(data)
      loadResumes()
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Upload a resume</h1>
        <p>Drop a PDF or DOCX — it's parsed into structured data automatically.</p>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="grid-2">
        <div>
          <FileDrop onFile={handleFile} disabled={uploading} />
          <div style={{ marginTop: 20 }}>
            <div className="section-title">Parsed resumes ({resumes.length})</div>
            {resumes.map((r) => (
              <div className="list-row" key={r.id}>
                <div>
                  <strong>{r.name || r.filename}</strong>
                  <div className="muted" style={{ fontSize: '0.82rem' }}>
                    {r.skills.slice(0, 5).join(', ')}
                    {r.skills.length > 5 ? '…' : ''}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div>
          {parsed ? (
            <ResumeCard data={parsed.data} filename={parsed.filename} />
          ) : (
            <div className="card empty-state">
              Parsed data appears here after upload.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
