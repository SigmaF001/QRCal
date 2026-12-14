import { EllipsisVertical, Eye, Trash2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import DeleteConfirm from './DeleteConfirm'
import EmptyHistory from './EmptyHistory'
import HistoryThumb from './HistoryThumb'
import './history.css'

function HistoryItem({ item, onDelete }) {
  const [menuOpen, setMenuOpen] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const ref = useRef(null)

  useEffect(() => {
    if (!menuOpen) return undefined
    const close = (e) => {
      if (e.type === 'keydown' ? e.key === 'Escape' : !ref.current?.contains(e.target)) setMenuOpen(false)
    }
    document.addEventListener('mousedown', close)
    document.addEventListener('keydown', close)
    return () => {
      document.removeEventListener('mousedown', close)
      document.removeEventListener('keydown', close)
    }
  }, [menuOpen])

  async function confirm() {
    setBusy(true)
    try {
      await onDelete(item.id)
    } finally {
      setBusy(false)
      setConfirming(false)
    }
  }

  return (
    <li className="card history-card" ref={ref}>
      <Link to={`/history/${item.id}`} className="history-row">
        <HistoryThumb item={item} />
      </Link>
      <div className="menu">
        <button
          type="button"
          className="icon-button"
          aria-label="ตัวเลือกเพิ่มเติม"
          aria-haspopup="menu"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((o) => !o)}
        >
          <EllipsisVertical size={20} aria-hidden="true" />
        </button>
        {menuOpen && (
          <div className="menu-popover" role="menu">
            <Link role="menuitem" to={`/history/${item.id}`} className="menu-item">
              <Eye size={16} aria-hidden="true" /> ดูรายละเอียด
            </Link>
            <button
              type="button"
              role="menuitem"
              className="menu-item menu-item-danger"
              onClick={() => {
                setMenuOpen(false)
                setConfirming(true)
              }}
            >
              <Trash2 size={16} aria-hidden="true" /> ลบ
            </button>
          </div>
        )}
      </div>
      {confirming && (
        <DeleteConfirm onConfirm={confirm} onCancel={() => setConfirming(false)} busy={busy} />
      )}
    </li>
  )
}

export default function HistoryList({ items, onDelete }) {
  if (items.length === 0) return <EmptyHistory />
  return (
    <ul className="history-grid">
      {items.map((item) => (
        <HistoryItem key={item.id} item={item} onDelete={onDelete} />
      ))}
    </ul>
  )
}
