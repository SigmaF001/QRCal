import { CloudUpload, ImageIcon } from 'lucide-react'
import { useState } from 'react'
import { ACCEPT, validateImageFile } from '../../utils/file'

export default function UploadDropzone({ onFileSelected, onError, disabled = false }) {
  const [dragging, setDragging] = useState(false)

  function handle(file) {
    if (!file || disabled) return
    const error = validateImageFile(file)
    if (error) onError?.(error)
    else onFileSelected(file)
  }

  return (
    <div className="dropzone-wrap">
      <div
        className={`dropzone${dragging ? ' is-dragging' : ''}`}
        onDragOver={(e) => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault()
          setDragging(false)
          handle(e.dataTransfer.files?.[0])
        }}
      >
        <CloudUpload className="dropzone-icon" size={52} strokeWidth={1.5} aria-hidden="true" />
        <p className="dropzone-text">
          ลากและวางภาพอาหารที่นี่
          <br />
          หรือ
        </p>
        <label className={`btn btn-primary${disabled ? ' is-disabled' : ''}`}>
          <ImageIcon size={20} aria-hidden="true" />
          เลือกไฟล์ภาพ
          <input
            type="file"
            accept={ACCEPT}
            className="visually-hidden"
            disabled={disabled}
            onChange={(e) => {
              handle(e.target.files?.[0])
              e.target.value = ''
            }}
          />
        </label>
      </div>
      <p className="dropzone-hint">รองรับไฟล์ JPG, JPEG, PNG (ขนาดไม่เกิน 10 MB)</p>
    </div>
  )
}
