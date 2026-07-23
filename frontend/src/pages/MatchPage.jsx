import { useEffect, useMemo, useState } from 'react'
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'
import api from '../api/client'
import SkillPills from '../components/SkillPills.jsx'

function scoreClass(score) {
  if (score >= 70) return 'good'
  if (score >= 40) return 'mid'
  return 'low'
}

export default function MatchPage() {
  const [resumes, setResumes] = useState([])
  const [jobs, setJobs] = useState([])
  const [resumeId, setResumeId] = useState('')
  const [jobId, setJobId] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/resumes').then((r) => setResumes(r.data)).catch(() => {})
    api.get('/jobs').then((r) => setJobs(r.data)).catch(() => {})
  }, [])

  const runMatch = async () => {
    if (!resumeId || !jobId) {
      setError('Pick a resume and a job.')
      return
    }
    setLoading(true)
    setError('')
    try {
      const { data } = await api.post('/match', { resume_id: resumeId, job_id: jobId })
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Match failed.')
    } finally {
      setLoading(false)
    }
  }

  const radarData = useMemo(() => {
    if (!result) return []
    const all = [...result.matched_skills, ...result.missing_skills].slice(0, 8)
    return all.map((skill) => ({
      skill,
      candidate: result.matched_skills.includes(skill) ? 1 : 0,
      required: 1,
    }))
  }, [result])

  return (
    <div>
      <div className="page-header">
        <h1>Match a candidate to a job</h1>
        <p>See the fit score, skill overlap, and a radar breakdown.</p>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="card" style={{ marginBottom: 20 }}>
        <div className="grid-2">
          <div className="field">
            <label>Resume</label>
            <select value={resumeId} onChange={(e) => setResumeId(e.target.value)}>
              <option value="">Select a resume…</option>
              {resumes.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name || r.filename}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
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
        </div>
        <button className="btn" onClick={runMatch} disabled={loading}>
          {loading ? 'Scoring…' : 'Compute match'}
        </button>
      </div>

      {result && (
        <div className="grid-2">
          <div className="card">
            <div className="section-title">Fit score</div>
            <div className={`score-big ${scoreClass(result.score)}`}>
              {result.score}
              <span style={{ fontSize: '1rem', color: 'var(--text-dim)' }}>/100</span>
            </div>
            <p style={{ marginTop: 12 }}>{result.explanation}</p>
            <div className="section-title">
              Semantic similarity: {Math.round(result.semantic_similarity * 100)}% ·
              Skill coverage: {Math.round(result.skill_coverage * 100)}%
            </div>
            <div className="section-title">Matched skills</div>
            <SkillPills skills={result.matched_skills} variant="matched" />
            <div className="section-title">Missing skills</div>
            <SkillPills skills={result.missing_skills} variant="missing" />
          </div>

          <div className="card">
            <div className="section-title">Skill overlap</div>
            {radarData.length === 0 ? (
              <div className="empty-state">No required skills to chart.</div>
            ) : (
              <ResponsiveContainer width="100%" height={320}>
                <RadarChart data={radarData} outerRadius="72%">
                  <PolarGrid />
                  <PolarAngleAxis dataKey="skill" tick={{ fontSize: 11 }} />
                  <PolarRadiusAxis domain={[0, 1]} tick={false} axisLine={false} />
                  <Radar
                    name="Required"
                    dataKey="required"
                    stroke="#9aa5b8"
                    fill="#9aa5b8"
                    fillOpacity={0.1}
                  />
                  <Radar
                    name="Candidate"
                    dataKey="candidate"
                    stroke="#4f46e5"
                    fill="#4f46e5"
                    fillOpacity={0.45}
                  />
                  <Tooltip />
                </RadarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
