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
    body: 'ใช้โมเดล AI แบบ open-source ชื่อ CLIP (ViT-B/16) รันบนเซิร์ฟเวอร์ของ QRCal เอง ไม่ต้องใช้ API แบบเสียเงิน โมเดลเปรียบเทียบภาพกับคำอธิบายเมนูกว่า 50 รายการ (zero-shot classification) แล้วเลือกเมนูที่ใกล้เคียงที่สุด จากนั้นดึงค่าโภชนาการต่อ 1 ที่มาตรฐานจากตารางอาหาร ผลแสดงเป็น Dashboard และกราฟด้วย Chart.js และเก็บประวัติในฐานข้อมูล SQLite',
  },
  {
    icon: TriangleAlert,
    title: 'ข้อจำกัด',
    list: [
      'วิเคราะห์อาหารจากภาพถ่ายเท่านั้น',
      'รู้จักเฉพาะเมนูที่อยู่ในรายการ (อาหารไทยยอดนิยมและอาหารทั่วไปกว่า 50 เมนู) ถ้าเป็นเมนูอื่น ระบบจะเลือกเมนูที่ใกล้เคียงที่สุด',
      'ค่าทางโภชนาการเป็นค่าประมาณต่อ 1 ที่มาตรฐาน ไม่ได้วัดปริมาณจริงจากภาพ ไม่รับประกันความแม่นยำ 100% และอาจคลาดเคลื่อนตามปริมาณและวิธีการปรุงจริง',
      'ไม่วินิจฉัยโรคหรือให้คำแนะนำทางการแพทย์',
      'ไม่มีระบบสั่งซื้อ จัดส่งอาหาร หรือวางแผนอาหารเฉพาะบุคคลในเวอร์ชันนี้',
    ],
  },
  {
    icon: ShieldCheck,
    title: 'ความเป็นส่วนตัว',
    body: 'ภาพที่อัปโหลดถูกวิเคราะห์บนเซิร์ฟเวอร์ของ QRCal เท่านั้น ไม่ถูกส่งต่อให้บริการภายนอก ผลที่ไม่ได้กดบันทึกและเก่ากว่า 24 ชั่วโมงจะถูกลบอัตโนมัติเมื่อเซิร์ฟเวอร์เริ่มทำงานใหม่ และคุณลบประวัติที่บันทึกไว้ได้ทุกเมื่อ',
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
