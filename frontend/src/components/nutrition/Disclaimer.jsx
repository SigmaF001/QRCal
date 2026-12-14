import { Info } from 'lucide-react'
import './nutrition.css'

export default function Disclaimer() {
  return (
    <p className="disclaimer">
      <Info size={20} aria-hidden="true" />
      <span>
        <strong>หมายเหตุ:</strong> ค่าทางโภชนาการเป็นการประเมินโดยประมาณจากภาพถ่าย
        อาจมีความคลาดเคลื่อนตามปริมาณและวิธีการปรุงจริง ไม่ใช่คำแนะนำทางการแพทย์
      </span>
    </p>
  )
}
