import { useEffect, useState } from 'react'
import api from '../api/client'
import SkillPills from '../components/SkillPills.jsx'

export default function JobsPage() {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [created, setCreated] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [jobs, setJobs] = useState([])

  const loadJobs = () => api.get('/jobs').then((r) => setJobs(r.data)).catch(() => {})
  useEffect(loadJobs, [])

  const submit = async () => {
    if (!description.trim()) {
      setError('Paste a job description first.')
      return
    }
    setSaving(true)
    setError('')
    try {
      const { data } = await api.post('/jobs', { title, description })
      setCreated(data)
      loadJobs()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create job.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Job descriptions</h1>
        <p>Paste a JD — required skills are extracted automatically.</p>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="grid-2">
        <div className="card">
          <div className="field">
            <label>Title</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Senior Backend Engineer"
            />
          </div>
          <div className="field">
            <label>Job description</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Paste the full job description…"
            />
          </div>
          <button className="btn" onClick={submit} disabled={saving}>
            {saving ? 'Parsing…' : 'Create & extract skills'}
          </button>
        </div>

        <div>
          {created && (
            <div className="card" style={{ marginBottom: 16 }}>
              <div className="section-title">Extracted required skills</div>
              <SkillPills skills={created.required_skills} variant="matched" />
            </div>
          )}
          <div className="section-title">All jobs ({jobs.length})</div>
          {jobs.map((j) => (
            <div className="list-row" key={j.id}>
              <div>
                <strong>{j.title || 'Untitled role'}</strong>
                <div className="muted" style={{ fontSize: '0.82rem' }}>
                  {j.required_skills.slice(0, 6).join(', ')}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
