---
title: QRCal
emoji: 🥗
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
short_description: AI วิเคราะห์ภาพอาหาร ประเมินแคลอรีและสารอาหาร
---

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
| `QRCAL_CLIP_VARIANT` | (ว่าง = ความละเอียดเต็ม) | `quantized` = โมเดลเล็ก ~150 MB สำหรับเครื่อง RAM น้อย |
| `QRCAL_DB_PATH` | `backend/data/qrcal.db` | ไฟล์ SQLite |
| `QRCAL_UPLOAD_DIR` | `backend/data/uploads` | โฟลเดอร์เก็บรูป |
| `QRCAL_CORS_ORIGINS` | `http://localhost:5173` | origin ที่อนุญาต (คั่นด้วย comma) |
| `QRCAL_STATIC_DIR` | (ว่าง) | โฟลเดอร์ frontend ที่ build แล้ว — ถ้าตั้งไว้ backend จะเสิร์ฟหน้าเว็บด้วย (ใช้ใน Docker) |

## Deploy ฟรีบน Hugging Face Spaces (Docker)

ไฟล์ [`Dockerfile`](Dockerfile) รวม frontend + backend เป็นบริการเดียวบนพอร์ต 7860 และดาวน์โหลดโมเดลไว้ตั้งแต่ตอน build
(หัวไฟล์ README นี้คือค่าตั้งของ Space: `sdk: docker`, `app_port: 7860`)

1. สมัคร/ล็อกอิน <https://huggingface.co> แล้วไปที่ **New Space** → ตั้งชื่อ → เลือก **Docker** → template **Blank** → ฮาร์ดแวร์ **CPU basic (free)** → **Create Space**
2. สร้าง access token ที่ *Settings → Access Tokens* (สิทธิ์ **Write**) — ใช้เป็นรหัสผ่านตอน `git push`
3. push โค้ดขึ้น Space ด้วยสคริปต์ (แทน `<user>/<space>` ด้วยของคุณ — ใส่ username และใช้ token เป็นรหัสผ่าน):

   ```bash
   scripts/deploy-hf-space.sh <user>/<space>
   ```

   สคริปต์จะส่งโค้ดที่ commit แล้วเป็น commit เดียว โดยตัดไฟล์รูปใน `docs/` ออก
   (Hugging Face ไม่รับ `git push` ที่มีไฟล์ไบนารีตรงๆ และหน้าเว็บไม่ได้ใช้ไฟล์เหล่านั้น)

4. รอ build ~5–10 นาที (ดูที่แท็บ *Logs*) แล้วเปิด `https://<user>-<space>.hf.space`

ทดสอบ image บนเครื่องตัวเองก่อนได้:

```bash
docker build -t qrcal .
docker run --rm -p 7860:7860 qrcal   # เปิด http://localhost:7860
```

ข้อควรรู้ของแพ็กเกจฟรี:
- **ประวัติและรูปจะหายเมื่อ Space รีสตาร์ท/build ใหม่** (เก็บใน `/tmp` เพราะไม่มีดิสก์ถาวร)
- **ทุกคนที่เปิดลิงก์เห็นและลบประวัติเดียวกัน** เพราะยังไม่มีระบบล็อกอิน — ถ้าไม่อยากให้คนนอกเข้า ตั้ง Space เป็น *Private*
- Space ที่ไม่มีคนใช้ ~48 ชม. จะหลับ การเปิดครั้งถัดไปต้องรอปลุกประมาณ 1 นาที

## หมายเหตุด้านความปลอดภัยและข้อจำกัด

- ไม่มี API key ใดๆ — ภาพถูกวิเคราะห์บนเซิร์ฟเวอร์เอง ไม่ถูกส่งต่อให้บริการภายนอก
- รู้จักเฉพาะเมนูใน `food_catalog.py` — เพิ่มเมนูได้โดยเพิ่มแถว (ชื่อ, คำอธิบายภาษาอังกฤษให้ CLIP, ค่าโภชนาการ)
- ตรวจชนิดไฟล์จากเนื้อหาจริง ย่อรูปไม่เกิน 1568 px ก่อนส่งให้ AI
- ผลที่ยังไม่กดบันทึกจะถูกลบอัตโนมัติเมื่อเกิน 24 ชั่วโมง (ตอนเริ่ม backend)
- ค่าทางโภชนาการเป็นค่าประมาณต่อ 1 ที่มาตรฐาน ไม่ได้วัดปริมาณจากภาพ และไม่ใช่คำแนะนำทางการแพทย์
