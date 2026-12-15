# QRCal – AI Food Nutrition Analyzer

เว็บไซต์วิเคราะห์ภาพถ่ายอาหารด้วย AI: ระบุชื่ออาหาร แคลอรี โปรตีน คาร์โบไฮเดรต และไขมัน (ต่อ 1 ที่มาตรฐาน)
แสดงผลเป็น Dashboard พร้อมกราฟสัดส่วนสารอาหาร และบันทึก/ดู/ลบประวัติได้ — **ใช้งานฟรี ไม่ต้องมี API key**

- Frontend: React (Vite) + Chart.js — `frontend/`
- Backend: FastAPI + SQLite — `backend/`
- AI: [CLIP ViT-B/16](https://huggingface.co/Xenova/clip-vit-base-patch16) (open-source) รันบนเซิร์ฟเวอร์ด้วย ONNX Runtime (CPU)
  จำแนกแบบ zero-shot เทียบกับรายการอาหารกว่า 50 เมนูใน [`backend/app/food_catalog.py`](backend/app/food_catalog.py)
  แล้วดึงค่าโภชนาการต่อ 1 ที่มาตรฐานจากตารางเดียวกัน
- เอกสาร: [requirements](docs/superpowers/specs/2026-12-14-qrcal-requirements.md) · [แผนการพัฒนา](docs/superpowers/plans/2026-12-14-qrcal-website.md) · [UI reference](docs/assets/ui-reference.png)

## ติดตั้งและรัน

ต้องมี Python ≥ 3.10 (แนะนำ 3.13) และ Node ≥ 20

### 1. Backend (พอร์ต 8000)

```bash
cd backend
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/uvicorn app.main:app --reload --port 8000
```

ครั้งแรกที่รัน backend จะดาวน์โหลดโมเดล CLIP จาก Hugging Face (~600 MB) มาเก็บใน `~/.cache/huggingface`
ระหว่างนั้น `/api/analyze` จะตอบว่าโมเดลยังไม่พร้อม — รอสักครู่แล้วลองใหม่

> หมายเหตุ: PyTorch ไม่จำเป็น — ใช้ ONNX Runtime ซึ่งติดตั้งได้ทั้ง Mac (Intel/Apple Silicon), Windows และ Linux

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
| `QRCAL_CLIP_REPO` | `Xenova/clip-vit-base-patch16` | repo ของโมเดล CLIP (ONNX) บน Hugging Face |
| `QRCAL_CLIP_VARIANT` | (ว่าง = ความละเอียดเต็ม) | ไฟล์รุ่นอื่นใน repo เช่น `quantized` — **ไม่แนะนำ** ทดสอบแล้วตอบผิดเยอะ ถ้า RAM น้อยให้ใช้ `QRCAL_VISION_MODEL` แทน |
| `QRCAL_VISION_MODEL` | (ว่าง = ใช้โมเดลภาพเต็มจาก Hugging Face) | path ของโมเดลภาพแบบ 8-bit ที่ `python -m app.prepare_model` สร้างให้ — ใช้ RAM ~165 MB แทน ~430 MB ผลแทบไม่ต่าง |
| `QRCAL_LABEL_CACHE` | `backend/data/label_embeddings.npz` | ไฟล์เก็บ embedding ของรายชื่ออาหาร ถ้ามีและตรงกับเมนู จะไม่ต้องโหลดโมเดลข้อความเลย (แก้ `food_catalog.py` แล้วระบบจะคำนวณใหม่เอง) |
| `QRCAL_ONNX_THREADS` | `0` (อัตโนมัติ) | จำนวน thread ของโมเดล — ตั้ง `1` บนเครื่องที่ CPU น้อยมาก |
| `QRCAL_DB_PATH` | `backend/data/qrcal.db` | ไฟล์ SQLite |
| `QRCAL_UPLOAD_DIR` | `backend/data/uploads` | โฟลเดอร์เก็บรูป |
| `QRCAL_CORS_ORIGINS` | `http://localhost:5173` | origin ที่อนุญาต (คั่นด้วย comma) |
| `QRCAL_STATIC_DIR` | (ว่าง) | โฟลเดอร์ frontend ที่ build แล้ว — ถ้าตั้งไว้ backend จะเสิร์ฟหน้าเว็บด้วย (ใช้ใน Docker) |

## Deploy ฟรีบน Render

ไฟล์ [`Dockerfile`](Dockerfile) รวม frontend + backend เป็นบริการเดียว (ฟังพอร์ตจาก `$PORT` ที่ Render กำหนด)
ตอน build จะดาวน์โหลด CLIP, ย่อโมเดลภาพเป็น 8-bit และคำนวณ embedding ของเมนูไว้ล่วงหน้า
เพื่อให้รันได้ใน instance ฟรีของ Render (RAM 512 MB, CPU 0.1) — ทดสอบด้วย Docker ที่จำกัดสเปกเท่ากันแล้ว ใช้ RAM สูงสุด ~240 MB และตอบถูกเท่าโมเดลเต็ม

1. push โค้ดขึ้น GitHub (repo นี้: `SigmaF001/QRCal`)
2. สมัคร/ล็อกอิน <https://render.com> ด้วยบัญชี GitHub
3. เลือกอย่างใดอย่างหนึ่ง:
   - **Blueprint** (ใช้ [`render.yaml`](render.yaml)): **New +** → **Blueprint** → เลือก repo → **Apply**
   - **ตั้งเอง**: **New +** → **Web Service** → เลือก repo → Language **Docker** → Instance Type **Free** →
     Health Check Path `/api/health` → **Deploy Web Service**
4. รอ build ~10 นาที (ดูที่แท็บ *Logs*) แล้วเปิด `https://<ชื่อ service>.onrender.com`

หลังจากนี้ทุกครั้งที่ push ขึ้น branch `main` Render จะ build และ deploy ใหม่ให้อัตโนมัติ

ทดสอบ image บนเครื่องตัวเองด้วยสเปกเดียวกับ Render ฟรี:

```bash
docker build -t qrcal .
docker run --rm -p 10000:10000 --memory=512m --cpus=0.1 qrcal   # เปิด http://localhost:10000
```

ข้อควรรู้ของแพ็กเกจฟรี:
- **ช้า**: CPU แค่ 0.1 core — วิเคราะห์รูปละประมาณ 10 วินาที และหลังเครื่องเปิดต้องรอโหลดโมเดลอีก ~1–2 นาที
  (ระหว่างนั้นหน้าเว็บจะแจ้งว่าโมเดลยังไม่พร้อม)
- **หลับเมื่อไม่มีคนใช้ 15 นาที**: การเปิดครั้งถัดไปต้องรอปลุก ~1 นาที แล้วรอโหลดโมเดลอีกรอบ
- **ประวัติและรูปจะหายเมื่อเครื่องหลับ/รีสตาร์ท/deploy ใหม่** (เก็บใน `/tmp` เพราะแพ็กเกจฟรีไม่มีดิสก์ถาวร)
- **ทุกคนที่เปิดลิงก์เห็นและลบประวัติเดียวกัน** เพราะยังไม่มีระบบล็อกอิน
- ใช้ได้ 750 ชั่วโมงต่อเดือนต่อ workspace (พอสำหรับเปิดทั้งเดือน 1 service)

## หมายเหตุด้านความปลอดภัยและข้อจำกัด

- ไม่มี API key ใดๆ — ภาพถูกวิเคราะห์บนเซิร์ฟเวอร์เอง ไม่ถูกส่งต่อให้บริการภายนอก
- รู้จักเฉพาะเมนูใน `food_catalog.py` — เพิ่มเมนูได้โดยเพิ่มแถว (ชื่อ, คำอธิบายภาษาอังกฤษให้ CLIP, ค่าโภชนาการ)
- ตรวจชนิดไฟล์จากเนื้อหาจริง ย่อรูปไม่เกิน 1568 px ก่อนส่งให้ AI
- ผลที่ยังไม่กดบันทึกจะถูกลบอัตโนมัติเมื่อเกิน 24 ชั่วโมง (ตอนเริ่ม backend)
- ค่าทางโภชนาการเป็นค่าประมาณต่อ 1 ที่มาตรฐาน ไม่ได้วัดปริมาณจากภาพ และไม่ใช่คำแนะนำทางการแพทย์
