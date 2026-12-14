import { LoaderCircle } from 'lucide-react'
import { useEffect, useState } from 'react'
import { deleteAnalysis, listHistory } from '../api/client'
import Alert from '../components/Alert'
import HistoryList from '../components/history/HistoryList'
import Disclaimer from '../components/nutrition/Disclaimer'
import './pages.css'

export default function HistoryPage() {
  const [items, setItems] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    listHistory()
      .then(setItems)
      .catch((err) => {
        setError(err.message)
        setItems([])
      })
  }, [])

  async function handleDelete(id) {
    setError(null)
    try {
      await deleteAnalysis(id)
    } catch (err) {
      if (err.status !== 404) {
        setError(err.message)
        return
      }
    }
    setItems((list) => list.filter((item) => item.id !== id))
  }

  return (
    <div className="page">
      <header className="page-header">
        <h1>ประวัติการวิเคราะห์</h1>
        <p>ผลการวิเคราะห์ที่คุณบันทึกไว้ เรียงจากล่าสุด</p>
      </header>
      {error && <Alert>{error}</Alert>}
      {items === null ? (
        <p className="muted">
          <LoaderCircle className="spin" size={18} aria-hidden="true" /> กำลังโหลด...
        </p>
      ) : (
        <HistoryList items={items} onDelete={handleDelete} />
      )}
      {items?.length > 0 && <Disclaimer />}
    </div>
  )
}
