import { useRef, useState } from 'react'

export default function FileDrop({ onFile, disabled }) {
  const [drag, setDrag] = useState(false)
  const inputRef = useRef(null)

  const handleDrop = (e) => {
    e.preventDefault()
    setDrag(false)
    if (disabled) return
    const file = e.dataTransfer.files?.[0]
    if (file) onFile(file)
  }

  return (
    <div
      className={`dropzone ${drag ? 'drag' : ''}`}
      onDragOver={(e) => {
        e.preventDefault()
        setDrag(true)
      }}
      onDragLeave={() => setDrag(false)}
      onDrop={handleDrop}
      onClick={() => !disabled && inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx"
        style={{ display: 'none' }}
        onChange={(e) => {
          const file = e.target.files?.[0]
          if (file) onFile(file)
        }}
      />
      <div style={{ fontSize: '2rem' }}>⬆️</div>
      <div>
        <strong>{disabled ? 'Parsing…' : 'Drag & drop a resume'}</strong>
      </div>
      <div style={{ fontSize: '0.85rem' }}>PDF or DOCX · or click to browse</div>
    </div>
  )
}
