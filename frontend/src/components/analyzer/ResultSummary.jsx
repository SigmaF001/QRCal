import { CircleCheck, UtensilsCrossed } from 'lucide-react'

export function portionText(record) {
  return record.portion_grams > 0
    ? `${record.portion_description_th} (≈ ${record.portion_grams} กรัม)`
    : record.portion_description_th
}

export default function ResultSummary({ record }) {
  const pct = Math.round(record.confidence * 100)
  return (
    <div className="result-summary">
      <span className="badge">
        <CircleCheck size={18} aria-hidden="true" />
        ผลการวิเคราะห์
      </span>
      <div>
        <h3 className="result-name">{record.food_name_th}</h3>
        {record.food_name_en && <p className="result-name-en">{record.food_name_en}</p>}
      </div>
      <span className="pill">{`ความมั่นใจ: ${pct}%`}</span>
      <hr className="divider" />
      <div className="portion">
        <UtensilsCrossed size={24} aria-hidden="true" />
        <div>
          <div className="portion-label">ปริมาณโดยประมาณ</div>
          <div className="portion-value">{portionText(record)}</div>
        </div>
      </div>
    </div>
  )
}
