import { CircleAlert } from 'lucide-react'

export default function Alert({ children, action }) {
  return (
    <div className="alert" role="alert">
      <CircleAlert size={20} aria-hidden="true" />
      <span className="alert-text">{children}</span>
      {action}
    </div>
  )
}
