import { ImageIcon, RefreshCw, Trash2 } from 'lucide-react'
import { ACCEPT, validateImageFile } from '../../utils/file'

export default function ImagePreview({ src, alt = "ภาพอาหารที่เลือก", onChange, onRemove, onError, disabled = false }) {
  if (!src) {
    return (
      <div className="preview preview-empty">
        <ImageIcon size={48} strokeWidth={1.4} aria-hidden="true" />
        <span>ภาพตัวอย่างจะแสดงที่นี่</span>
      </div>
    )
  }
  return (
    <div className="preview">
      <img src={src} alt={alt} />
      {onChange && (
        <div className="preview-actions">
          <label className={`btn btn-ghost btn-small${disabled ? ' is-disabled' : ''}`}>
            <RefreshCw size={16} aria-hidden="true" />
            เปลี่ยนภาพ
            <input
              type="file"
              accept={ACCEPT}
              className="visually-hidden"
              disabled={disabled}
              onChange={(e) => {
                const file = e.target.files?.[0]
                e.target.value = ''
                if (!file) return
                const error = validateImageFile(file)
                if (error) onError?.(error)
                else onChange(file)
              }}
            />
          </label>
          <button
            type="button"
            className="btn btn-ghost btn-icon"
            onClick={onRemove}
            disabled={disabled}
            aria-label="ลบภาพ"
          >
            <Trash2 size={18} aria-hidden="true" />
          </button>
        </div>
      )}
    </div>
  )
}
