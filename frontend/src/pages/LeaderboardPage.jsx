import { useEffect, useState } from 'react'
import api from '../api/client'
import SkillPills from '../components/SkillPills.jsx'

function scoreColor(score) {
  if (score >= 70) return 'var(--green)'
  if (score >= 40) return 'var(--amber)'
  return 'var(--red)'
}

export default function LeaderboardPage() {
  const [jobs, setJobs] = useState([])
  const [jobId, setJobId] = useState('')
  const [ranked, setRanked] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    api.get('/jobs').then((r) => setJobs(r.data)).catch(() => {})
  }, [])

  useEffect(() => {
    if (!jobId) {
      setRanked([])
      return
    }
    setLoading(true)
    api
      .get(`/jobs/${jobId}/candidates`)
      .then((r) => setRanked(r.data))
      .finally(() => setLoading(false))
  }, [jobId])

  return (
    <div>
      <div className="page-header">
        <h1>Candidate leaderboard</h1>
        <p>Pick a job to rank every uploaded resume by fit.</p>
      </div>

      <div className="card" style={{ marginBottom: 20 }}>
        <label>Job</label>
        <select value={jobId} onChange={(e) => setJobId(e.target.value)}>
          <option value="">Select a job…</option>
          {jobs.map((j) => (
            <option key={j.id} value={j.id}>
              {j.title || 'Untitled role'}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="loading">Ranking…</div>
      ) : ranked.length === 0 ? (
        <div className="empty-state">
          {jobId ? 'No resumes uploaded yet.' : 'Select a job above.'}
        </div>
      ) : (
        ranked.map((c, i) => (
          <div className="rank-row" key={c.resume_id}>
            <div className="rk">#{i + 1}</div>
            <div style={{ flex: 1 }}>
              <strong>{c.name || c.filename}</strong>
              <div style={{ marginTop: 4 }}>
                <SkillPills skills={c.matched_skills} variant="matched" />
              </div>
              {c.missing_skills.length > 0 && (
                <div style={{ marginTop: 4 }}>
                  <SkillPills skills={c.missing_skills.slice(0, 6)} variant="missing" />
                </div>
              )}
            </div>
            <div className="score" style={{ color: scoreColor(c.score) }}>
              {c.score}
            </div>
          </div>
        ))
      )}
    </div>
  )
}
