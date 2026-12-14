import { CalendarDays } from 'lucide-react'
import { formatThaiDateTime } from '../../utils/date'
import { formatNumber } from '../../utils/nutrition'

export default function HistoryThumb({ item }) {
  return (
    <>
      <img className="history-img" src={item.image_url} alt="" loading="lazy" />
      <span className="history-text">
        <span className="history-name">{item.food_name_th}</span>
        <span className="history-kcal">{`≈ ${formatNumber(item.calories_kcal, 0)} kcal`}</span>
        <span className="history-date">
          <CalendarDays size={15} aria-hidden="true" />
          {formatThaiDateTime(item.created_at)}
        </span>
      </span>
    </>
  )
}
