import { Bell, ChevronDown, UserRound } from 'lucide-react'
import Logo from './Logo'

export default function Topbar() {
  return (
    <header className="topbar">
      <div className="topbar-brand">
        <Logo />
      </div>
      <div className="topbar-actions" aria-hidden="true">
        <span className="topbar-icon"><Bell size={26} strokeWidth={1.8} /></span>
        <span className="topbar-user">
          <span className="avatar"><UserRound size={22} /></span>
          <span className="topbar-user-name">ผู้ใช้</span>
          <ChevronDown size={18} />
        </span>
      </div>
    </header>
  )
}
