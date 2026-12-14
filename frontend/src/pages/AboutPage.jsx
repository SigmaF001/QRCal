import { Camera, Info, ShieldCheck, Sparkles, TriangleAlert } from 'lucide-react'
import './pages.css'

const SECTIONS = [
  {
    icon: Info,
    title: 'QRCal คืออะไร?',
    body: 'QRCal (AI Food Nutrition Analyzer) คือเว็บไซต์ที่ใช้ AI วิเคราะห์ภาพถ่ายอาหาร เพื่อระบุชนิดอาหารและประเมินพลังงาน โปรตีน คาร์โบไฮเดรต และไขมัน พร้อมปริมาณอาหารโดยประมาณ',
  },
  {
    icon: Camera,
    title: 'ใช้งานอย่างไร',
    list: [
      'เลือกหรือลากภาพอาหาร (JPG, JPEG, PNG ไม่เกิน 10 MB)',
      'ตรวจดูภาพตัวอย่าง แล้วกด "เริ่มวิเคราะห์"',
      'ดูผลโภชนาการและกราฟสัดส่วนสารอาหาร',
      'กด "บันทึกผล" เพื่อเก็บไว้ในประวัติ ดูย้อนหลังหรือลบได้ทุกเมื่อ',
    ],
  },
  {
    icon: Sparkles,
    title: 'เทคโนโลยีที่ใช้',
    body: 'ภาพจะถูกย่อขนาดแล้วส่งให้ Claude (Vision AI ของ Anthropic) วิเคราะห์ผ่านเซิร์ฟเวอร์ของ QRCal ผลลัพธ์แสดงเป็น Dashboard และกราฟด้วย Chart.js และเก็บประวัติในฐานข้อมูล SQLite',
  },
  {
    icon: TriangleAlert,
    title: 'ข้อจำกัด',
    list: [
      'วิเคราะห์อาหารจากภาพถ่ายเท่านั้น',
      'ค่าทางโภชนาการเป็นค่าประมาณ ไม่รับประกันความแม่นยำ 100% และอาจคลาดเคลื่อนตามปริมาณและวิธีการปรุงจริง',
      'ไม่วินิจฉัยโรคหรือให้คำแนะนำทางการแพทย์',
      'ไม่มีระบบสั่งซื้อ จัดส่งอาหาร หรือวางแผนอาหารเฉพาะบุคคลในเวอร์ชันนี้',
    ],
  },
  {
    icon: ShieldCheck,
    title: 'ความเป็นส่วนตัว',
    body: 'ภาพที่อัปโหลดเก็บไว้บนเซิร์ฟเวอร์ของ QRCal และส่งให้ Anthropic เพื่อวิเคราะห์เท่านั้น ผลที่ไม่ได้กดบันทึกและเก่ากว่า 24 ชั่วโมงจะถูกลบอัตโนมัติเมื่อเซิร์ฟเวอร์เริ่มทำงานใหม่ และคุณลบประวัติที่บันทึกไว้ได้ทุกเมื่อ API Key ของระบบเก็บไว้ที่เซิร์ฟเวอร์ ไม่ถูกส่งไปยังเบราว์เซอร์',
  },
]

export default function AboutPage() {
  return (
    <div className="page">
      <header className="page-header">
        <h1>เกี่ยวกับ QRCal</h1>
        <p>AI Food Nutrition Analyzer</p>
      </header>
      <div className="about-grid">
        {SECTIONS.map(({ icon: Icon, title, body, list }) => (
          <section key={title} className="card about-section">
            <h2 className="card-title">
              <Icon size={24} aria-hidden="true" />
              {title}
            </h2>
            {body && <p>{body}</p>}
            {list && (
              <ul>
                {list.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            )}
          </section>
        ))}
      </div>
    </div>
  )
}
