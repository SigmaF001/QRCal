import { Camera, Clock, House, Info } from 'lucide-react'

export const NAV_ITEMS = [
  { to: '/', label: 'หน้าแรก', short: 'หน้าแรก', icon: House, end: true },
  { to: '/analyze', label: 'วิเคราะห์อาหาร', short: 'วิเคราะห์', icon: Camera },
  { to: '/history', label: 'ประวัติการวิเคราะห์', short: 'ประวัติ', icon: Clock },
  { to: '/about', label: 'เกี่ยวกับ QRCal', short: 'เกี่ยวกับ', icon: Info },
]
