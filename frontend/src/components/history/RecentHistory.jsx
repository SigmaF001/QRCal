import { ChevronRight, Clock } from 'lucide-react'
import { Link } from 'react-router-dom'
import EmptyHistory from './EmptyHistory'
import HistoryThumb from './HistoryThumb'
import './history.css'

export default function RecentHistory({ items }) {
  return (
    <section className="card recent" aria-labelledby="recent-title">
      <div className="recent-head">
        <h2 className="card-title" id="recent-title">
          <Clock size={28} aria-hidden="true" />
          ประวัติล่าสุด
        </h2>
        <Link to="/history" className="see-all">
          ดูทั้งหมด <ChevronRight size={18} aria-hidden="true" />
        </Link>
      </div>
      {items.length === 0 ? (
        <EmptyHistory />
      ) : (
        <ul className="recent-list">
          {items.map((item) => (
            <li key={item.id}>
              <Link to={`/history/${item.id}`} className="history-row">
                <HistoryThumb item={item} />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
