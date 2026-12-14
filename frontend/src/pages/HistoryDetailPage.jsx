import { ChevronLeft, LoaderCircle, Trash2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { deleteAnalysis, getAnalysis } from '../api/client'
import Alert from '../components/Alert'
import ImagePreview from '../components/analyzer/ImagePreview'
import ResultSummary from '../components/analyzer/ResultSummary'
import DeleteConfirm from '../components/history/DeleteConfirm'
import NutritionDetails from '../components/nutrition/NutritionDetails'
import { formatThaiDateTime } from '../utils/date'
import '../components/analyzer/analyzer.css'
import '../components/history/history.css'
import './pages.css'

export default function HistoryDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [record, setRecord] = useState(null)
  const [error, setError] = useState(null)
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let active = true
    getAnalysis(id)
      .then((r) => active && setRecord(r))
      .catch((err) => active && setError(err.message))
    return () => {
      active = false
    }
  }, [id])

  async function handleDelete() {
    setBusy(true)
    try {
      await deleteAnalysis(id)
      navigate('/history')
    } catch (err) {
      if (err.status === 404) navigate('/history')
      else setError(err.message)
    } finally {
      setBusy(false)
      setConfirming(false)
    }
  }

  return (
    <div className="page">
      <Link to="/history" className="back-link">
        <ChevronLeft size={18} aria-hidden="true" /> กลับไปหน้าประวัติ
      </Link>
      {error && <Alert>{error}</Alert>}
      {!record && !error && (
        <p className="muted">
          <LoaderCircle className="spin" size={18} aria-hidden="true" /> กำลังโหลด...
        </p>
      )}
      {record && (
        <section className="card detail" aria-label={record.food_name_th}>
          <div className="detail-top">
            <ImagePreview src={record.image_url} alt={record.food_name_th} />
            <div className="detail-meta">
              <ResultSummary record={record} />
              <p className="muted">วิเคราะห์เมื่อ {formatThaiDateTime(record.created_at)}</p>
            </div>
          </div>
          <NutritionDetails record={record} />
          <div className="detail-actions">
            {confirming ? (
              <DeleteConfirm onConfirm={handleDelete} onCancel={() => setConfirming(false)} busy={busy} />
            ) : (
              <button type="button" className="btn btn-outline" onClick={() => setConfirming(true)}>
                <Trash2 size={18} aria-hidden="true" /> ลบประวัตินี้
              </button>
            )}
          </div>
        </section>
      )}
    </div>
  )
}
