import { Camera, Check, Download, LoaderCircle, RotateCcw, ScanSearch } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { analyzeImage, saveAnalysis } from '../../api/client'
import Alert from '../Alert'
import NutritionDetails from '../nutrition/NutritionDetails'
import ImagePreview from './ImagePreview'
import ResultSummary from './ResultSummary'
import UploadDropzone from './UploadDropzone'
import './analyzer.css'

const IDLE = { status: 'idle', file: null, previewUrl: null, record: null, error: null, saved: false }

export default function Analyzer({ onSaved }) {
  const [state, setState] = useState(IDLE)
  const [saving, setSaving] = useState(false)
  const previewRef = useRef(null)

  useEffect(() => () => previewRef.current && URL.revokeObjectURL(previewRef.current), [])

  function setPreview(file) {
    if (previewRef.current) URL.revokeObjectURL(previewRef.current)
    previewRef.current = file ? URL.createObjectURL(file) : null
    return previewRef.current
  }

  function selectFile(file) {
    const previewUrl = setPreview(file)
    setState({ ...IDLE, status: 'preview', file, previewUrl })
  }

  function reset() {
    setPreview(null)
    setState(IDLE)
  }

  function showError(message) {
    setState((s) => ({ ...s, status: s.file ? 'error' : 'idle', error: message }))
  }

  async function analyze() {
    setState((s) => ({ ...s, status: 'analyzing', error: null }))
    try {
      const record = await analyzeImage(state.file)
      setState((s) => ({ ...s, status: 'result', record, saved: false }))
    } catch (err) {
      setState((s) => ({ ...s, status: 'error', error: err.message }))
    }
  }

  async function save() {
    const id = state.record.id
    setSaving(true)
    try {
      const record = await saveAnalysis(id)
      // The user may have moved on to another photo while the save was in flight.
      setState((s) => (s.record?.id === id ? { ...s, record, saved: true } : s))
      onSaved?.(record)
    } catch (err) {
      setState((s) => (s.record?.id === id ? { ...s, error: err.message } : s))
    } finally {
      setSaving(false)
    }
  }

  const busy = state.status === 'analyzing'
  const hasResult = state.status === 'result'

  return (
    <section className="card analyzer" aria-labelledby="analyzer-title">
      <h2 className="card-title" id="analyzer-title">
        <Camera size={28} aria-hidden="true" />
        วิเคราะห์อาหารจากภาพ
      </h2>

      <div className="analyzer-grid">
        <UploadDropzone onFileSelected={selectFile} onError={showError} disabled={busy} />
        <ImagePreview
          src={state.previewUrl}
          onChange={selectFile}
          onRemove={reset}
          onError={showError}
          disabled={busy}
        />
        <div className="analyzer-side" aria-live="polite">
          {state.status === 'idle' && (
            <div className="side-placeholder">
              <ScanSearch size={40} strokeWidth={1.5} aria-hidden="true" />
              <p>เลือกภาพอาหาร แล้วกดเริ่มวิเคราะห์ AI จะประเมินชนิดอาหารและคุณค่าทางโภชนาการให้</p>
            </div>
          )}
          {state.status === 'preview' && (
            <div className="side-placeholder">
              <p>ภาพพร้อมแล้ว กดปุ่มด้านล่างเพื่อเริ่มวิเคราะห์</p>
              <button type="button" className="btn btn-primary" onClick={analyze}>
                <ScanSearch size={20} aria-hidden="true" />
                เริ่มวิเคราะห์
              </button>
            </div>
          )}
          {busy && (
            <div className="side-placeholder">
              <LoaderCircle className="spin" size={40} aria-hidden="true" />
              <p>กำลังวิเคราะห์ด้วย AI...</p>
            </div>
          )}
          {state.status === 'error' && (
            <div className="side-placeholder">
              <button type="button" className="btn btn-primary" onClick={analyze}>
                <RotateCcw size={18} aria-hidden="true" />
                ลองอีกครั้ง
              </button>
            </div>
          )}
          {hasResult && <ResultSummary record={state.record} />}
        </div>
      </div>

      {state.error && <Alert>{state.error}</Alert>}

      {hasResult && <NutritionDetails record={state.record} />}

      {hasResult && (
        <div className="analyzer-actions">
          <button
            type="button"
            className="btn btn-outline"
            onClick={save}
            disabled={saving || state.saved}
          >
            {state.saved ? <Check size={20} aria-hidden="true" /> : <Download size={20} aria-hidden="true" />}
            {state.saved ? 'บันทึกแล้ว' : saving ? 'กำลังบันทึก...' : 'บันทึกผล'}
          </button>
          <button type="button" className="btn btn-primary" onClick={reset}>
            <RotateCcw size={20} aria-hidden="true" />
            วิเคราะห์ภาพใหม่
          </button>
        </div>
      )}
    </section>
  )
}
