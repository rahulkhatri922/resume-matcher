export default function SkillPills({ skills, variant = '' }) {
  if (!skills || skills.length === 0) {
    return <span className="muted" style={{ fontSize: '0.85rem' }}>—</span>
  }
  return (
    <div className="pills">
      {skills.map((s) => (
        <span key={s} className={`pill ${variant}`}>
          {s}
        </span>
      ))}
    </div>
  )
}
