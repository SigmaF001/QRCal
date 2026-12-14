export function LogoMark({ size = 48 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" fill="none" aria-hidden="true">
      <path
        d="M4 15V8a4 4 0 0 1 4-4h7M33 4h7a4 4 0 0 1 4 4v7M44 33v7a4 4 0 0 1-4 4h-7M15 44H8a4 4 0 0 1-4-4v-7"
        stroke="#2E7D32"
        strokeWidth="4"
        strokeLinecap="round"
      />
      <path d="M14 33c0-10 7-18 20-18 0 12-7 19-18 19" fill="#4CAF50" />
      <path d="M15 33c4-6 9-10 15-13" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
    </svg>
  )
}

export default function Logo() {
  return (
    <div className="logo">
      <LogoMark />
      <div>
        <div className="logo-name">QRCal</div>
        <div className="logo-tagline">AI Food Nutrition Analyzer</div>
      </div>
    </div>
  )
}
