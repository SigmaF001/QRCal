import { Droplet, Drumstick, Flame, Leaf, Wheat } from 'lucide-react'
import { formatNumber } from '../../utils/nutrition'
import './nutrition.css'

const ROWS = [
  { field: 'protein_g', label: 'โปรตีน', icon: Drumstick },
  { field: 'carbs_g', label: 'คาร์โบไฮเดรต', icon: Wheat },
  { field: 'fat_g', label: 'ไขมัน', icon: Droplet },
]

export default function NutritionCard({ record }) {
  return (
    <section className="sub-card nutrition-card" aria-labelledby="nutrition-title">
      <h3 className="sub-title" id="nutrition-title">
        <Leaf size={22} aria-hidden="true" />
        คุณค่าทางโภชนาการ <span className="sub-title-note">(โดยประมาณ)</span>
      </h3>
      <div className="nutrition-body">
        <div className="energy">
          <Flame className="energy-icon" size={40} aria-hidden="true" />
          <div>
            <div className="energy-label">พลังงาน</div>
            <div className="energy-value">{`${formatNumber(record.calories_kcal, 0)} kcal`}</div>
          </div>
        </div>
        <ul className="macro-rows">
          {ROWS.map(({ field, label, icon: Icon }) => (
            <li key={field} className="macro-row">
              <Icon size={22} aria-hidden="true" />
              <span className="macro-row-label">{label}</span>
              <span className="macro-row-value">{`${formatNumber(record[field])} g`}</span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
