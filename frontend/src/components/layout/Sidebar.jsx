import { NavLink } from 'react-router-dom'
import Logo from './Logo'
import { NAV_ITEMS } from './navItems'
import SaladIllustration from './SaladIllustration'

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <Logo />
      <nav className="nav" aria-label="เมนูหลัก">
        {NAV_ITEMS.map(({ to, label, short, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} className="nav-link" aria-label={label}>
            <Icon size={24} strokeWidth={1.8} aria-hidden="true" />
            <span className="nav-label-full">{label}</span>
            <span className="nav-label-short" aria-hidden="true">{short}</span>
          </NavLink>
        ))}
      </nav>
      <SaladIllustration />
    </aside>
  )
}
