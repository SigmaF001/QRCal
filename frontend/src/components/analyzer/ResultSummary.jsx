import { CircleAlert, CircleCheck, UtensilsCrossed } from 'lucide-react'

const LOW_CONFIDENCE = 0.5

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
      {record.confidence < LOW_CONFIDENCE && (
        <p className="low-confidence">
          <CircleAlert size={16} aria-hidden="true" />
          AI ไม่ค่อยมั่นใจกับภาพนี้ ผลอาจไม่ถูกต้อง ลองถ่ายให้เห็นอาหารชัดขึ้น
        </p>
      )}
      <hr className="divider" />
      <div className="portion">
        <UtensilsCrossed size={24} aria-hidden="true" />
        <div>
          <div className="portion-label">ปริมาณอ้างอิง (1 ที่มาตรฐาน)</div>
          <div className="portion-value">{portionText(record)}</div>
        </div>
      </div>
    </div>
  )
}
