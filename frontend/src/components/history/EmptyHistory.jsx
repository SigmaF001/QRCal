import { Clock } from 'lucide-react'

export default function EmptyHistory() {
  return (
    <div className="history-empty">
      <Clock size={32} strokeWidth={1.5} aria-hidden="true" />
      <p>ยังไม่มีประวัติการวิเคราะห์</p>
    </div>
  )
}
