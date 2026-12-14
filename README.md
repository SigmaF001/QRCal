# QRCal – AI Food Nutrition Analyzer

เว็บไซต์วิเคราะห์ภาพถ่ายอาหารด้วย AI: ระบุชื่ออาหาร ปริมาณโดยประมาณ แคลอรี โปรตีน คาร์โบไฮเดรต และไขมัน
แสดงผลเป็น Dashboard พร้อมกราฟสัดส่วนสารอาหาร และบันทึก/ดู/ลบประวัติได้

- Frontend: React (Vite) + Chart.js — `frontend/`
- Backend: FastAPI + SQLite + Claude Vision (Anthropic Python SDK) — `backend/`
- เอกสาร: [requirements](docs/superpowers/specs/2026-12-14-qrcal-requirements.md) · [แผนการพัฒนา](docs/superpowers/plans/2026-12-14-qrcal-website.md) · [UI reference](docs/assets/ui-reference.png)

## ติดตั้งและรัน

ต้องมี Python ≥ 3.10 (แนะนำ 3.13) และ Node ≥ 20

### 1. Backend (พอร์ต 8000)

```bash
cd backend
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
```

ตั้งค่า credentials ของ Claude อย่างใดอย่างหนึ่ง:

```bash
ant auth login   # or set ANTHROPIC_API_KEY in backend/.env
```

แล้วรัน:

```bash
.venv/bin/uvicorn app.main:app --reload --port 8000
```

ทดสอบการเชื่อมต่อ AI กับรูปจริงหนึ่งรูป (มีค่าใช้จ่าย API เล็กน้อย):

```bash
.venv/bin/python -m app.analyzer path/to/food.jpg
```

### 2. Frontend (พอร์ต 5173)

```bash
cd frontend
npm install
npm run dev
```

เปิด http://localhost:5173 — Vite จะ proxy `/api` ไปที่ backend ให้อัตโนมัติ

## การทดสอบ

```bash
cd backend && .venv/bin/pytest -q
cd frontend && npm test && npm run build
```

## Environment variables (backend)

| ตัวแปร | ค่าเริ่มต้น | ความหมาย |
|---|---|---|
| `ANTHROPIC_API_KEY` | – | API key ของ Claude (ไม่ต้องใส่ถ้าใช้ `ant auth login`) |
| `QRCAL_MODEL` | `claude-opus-5-5` | โมเดลที่ใช้วิเคราะห์ภาพ |
| `QRCAL_EFFORT` | `medium` | ระดับ effort (`low` เร็วกว่า, `high` ละเอียดกว่า) |
| `QRCAL_DB_PATH` | `backend/data/qrcal.db` | ไฟล์ SQLite |
| `QRCAL_UPLOAD_DIR` | `backend/data/uploads` | โฟลเดอร์เก็บรูป |
| `QRCAL_CORS_ORIGINS` | `http://localhost:5173` | origin ที่อนุญาต (คั่นด้วย comma) |

## หมายเหตุด้านความปลอดภัยและข้อจำกัด

- API key อยู่ที่ backend เท่านั้น (`backend/.env` อยู่ใน `.gitignore`) เบราว์เซอร์ไม่เคยเห็น key
- ตรวจชนิดไฟล์จากเนื้อหาจริง ย่อรูปไม่เกิน 1568 px ก่อนส่งให้ AI
- ผลที่ยังไม่กดบันทึกจะถูกลบอัตโนมัติเมื่อเกิน 24 ชั่วโมง (ตอนเริ่ม backend)
- ค่าทางโภชนาการเป็นค่าประมาณจากภาพ ไม่ใช่คำแนะนำทางการแพทย์
