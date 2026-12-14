import './home.css'

function PhoneIllustration() {
  return (
    <svg className="hero-art" viewBox="0 0 420 260" aria-hidden="true">
      <path d="M396 40c-10 22-34 30-56 26 8-22 30-32 56-26Z" fill="#a5d66f" />
      <path d="M350 92c-4 14-18 20-32 16 4-14 18-20 32-16Z" fill="#c5e1a5" />
      <path d="M118 20l4 12 12 4-12 4-4 12-4-12-12-4 12-4Z" fill="#8bc34a" />
      <g transform="rotate(-8 150 140)">
        <rect x="92" y="18" width="128" height="230" rx="22" fill="#e8f5e3" stroke="#66bb6a" strokeWidth="6" />
        <rect x="132" y="30" width="48" height="6" rx="3" fill="#66bb6a" />
        <rect x="60" y="70" width="150" height="150" rx="20" fill="#4caf50" />
        <path d="M80 104v-14h14M176 90h14v14M190 186v14h-14M94 200H80v-14" stroke="#fff" strokeWidth="6" strokeLinecap="round" fill="none" />
        <circle cx="135" cy="145" r="48" fill="#fff" />
        <circle cx="135" cy="145" r="40" fill="#f6f1e7" />
        <ellipse cx="146" cy="132" rx="22" ry="14" fill="#e6a85c" />
        <path d="M130 128h30M128 136h30" stroke="#c4782f" strokeWidth="3" />
        <circle cx="116" cy="158" r="12" fill="#6fbf4a" />
        <circle cx="132" cy="168" r="8" fill="#81c784" />
        <circle cx="150" cy="162" r="10" fill="#d9a441" />
      </g>
      <g transform="rotate(5 320 160)">
        <rect x="248" y="78" width="150" height="160" rx="16" fill="#fff" stroke="#e3eedc" strokeWidth="2" />
        {['Calories', 'Protein', 'Carbs', 'Fat'].map((t, i) => (
          <g key={t} transform={`translate(262 ${104 + i * 36})`}>
            <circle cx="8" cy="0" r="8" fill={['#66bb6a', '#4caf50', '#8bc34a', '#a5d66f'][i]} />
            <text x="26" y="5" fontSize="14" fill="#3c4a3c" fontFamily="Prompt, sans-serif">{t}</text>
            <line x1="0" y1="18" x2="122" y2="18" stroke="#eef4ea" strokeWidth="2" />
          </g>
        ))}
      </g>
    </svg>
  )
}

export default function Hero() {
  return (
    <section className="hero">
      <div className="hero-text">
        <h1>
          <span className="hero-brand">QRCal</span>
          <span className="hero-title">วิเคราะห์โภชนาการอาหารด้วย AI</span>
        </h1>
        <p>
          อัปโหลดภาพอาหาร แล้วให้ AI ช่วยระบุประเภทอาหาร
          <br className="hide-mobile" />
          และประเมินคุณค่าทางโภชนาการให้คุณได้ทันที
        </p>
      </div>
      <PhoneIllustration />
    </section>
  )
}
