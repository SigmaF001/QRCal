import { Info } from 'lucide-react'
import './home.css'

function Mascot() {
  return (
    <svg className="about-mascot" viewBox="0 0 160 120" aria-hidden="true">
      <path d="M20 40l10 8M14 60h12M24 80l10-6" stroke="#2e7d32" strokeWidth="4" strokeLinecap="round" />
      <path d="M112 8c10 2 16 10 14 20-10-2-16-10-14-20Z" fill="#66bb6a" />
      <line x1="112" y1="14" x2="104" y2="30" stroke="#2e7d32" strokeWidth="3" />
      <rect x="56" y="30" width="92" height="74" rx="30" fill="#fff" stroke="#2e7d32" strokeWidth="4" />
      <rect x="68" y="44" width="68" height="44" rx="18" fill="#2e7d32" />
      <ellipse cx="88" cy="64" rx="6" ry="8" fill="#fff" />
      <ellipse cx="116" cy="64" rx="6" ry="8" fill="#fff" />
      <path d="M94 76q8 6 16 0" stroke="#fff" strokeWidth="3" fill="none" strokeLinecap="round" />
      <path d="M44 70v40M38 70v12M50 70v12M38 82q6 8 12 0" stroke="#2e7d32" strokeWidth="4" fill="none" strokeLinecap="round" />
    </svg>
  )
}

export default function AboutCard() {
  return (
    <section className="card about-card" aria-labelledby="about-title">
      <h2 className="card-title" id="about-title">
        <Info size={26} aria-hidden="true" />
        QRCal คืออะไร?
      </h2>
      <p>เครื่องมือวิเคราะห์อาหารด้วย AI ที่ช่วยระบุประเภทอาหารและประเมินคุณค่าทางโภชนาการอย่างรวดเร็ว</p>
      <Mascot />
    </section>
  )
}
