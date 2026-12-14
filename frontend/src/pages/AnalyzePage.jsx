import Analyzer from '../components/analyzer/Analyzer'
import './pages.css'

export default function AnalyzePage() {
  return (
    <div className="page">
      <header className="page-header">
        <h1>วิเคราะห์อาหาร</h1>
        <p>อัปโหลดภาพอาหาร 1 ภาพ แล้วให้ AI ประเมินชนิดอาหาร ปริมาณ และคุณค่าทางโภชนาการ</p>
      </header>
      <Analyzer />
    </div>
  )
}
