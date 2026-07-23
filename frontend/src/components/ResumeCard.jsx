import SkillPills from './SkillPills.jsx'

export default function ResumeCard({ data, filename }) {
  return (
    <div className="card resume-card">
      <h3>{data.name || 'Unknown candidate'}</h3>
      <div className="contact">
        {[data.email, data.phone].filter(Boolean).join(' · ')}
        {filename ? ` · ${filename}` : ''}
      </div>

      {data.summary && <p style={{ marginTop: 0 }}>{data.summary}</p>}

      <div className="section-title">Skills</div>
      <SkillPills skills={data.skills} />

      {data.experience?.length > 0 && (
        <>
          <div className="section-title">Experience</div>
          {data.experience.map((e, i) => (
            <div className="exp-item" key={i}>
              <div className="role">
                {e.role}
                {e.company ? ` · ${e.company}` : ''}
              </div>
              <div className="sub">{e.duration}</div>
              {e.description && (
                <div style={{ fontSize: '0.88rem' }}>{e.description}</div>
              )}
            </div>
          ))}
        </>
      )}

      {data.education?.length > 0 && (
        <>
          <div className="section-title">Education</div>
          {data.education.map((e, i) => (
            <div className="exp-item" key={i}>
              <div className="role">{e.degree}</div>
              <div className="sub">
                {[e.institution, e.year].filter(Boolean).join(' · ')}
              </div>
            </div>
          ))}
        </>
      )}
    </div>
  )
}
