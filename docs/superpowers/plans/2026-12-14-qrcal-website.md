# QRCal Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** สร้างเว็บ QRCal ให้ผู้ใช้อัปโหลดรูปอาหาร แล้ว Claude Vision บอกชื่ออาหาร ปริมาณ แคลอรี และสารอาหารหลัก แสดงผลเป็น Dashboard พร้อมกราฟ บันทึก ดู และลบประวัติได้

**Architecture:** แยกเป็นสองส่วน ส่วนแรกคือ React SPA (Vite) ซึ่งเรียกเฉพาะ `/api/*` ส่วนที่สองคือ FastAPI backend ที่ตรวจและย่อรูป เรียก Claude ผ่าน Anthropic Python SDK แบบ structured output (Pydantic) แล้วเก็บผลลง SQLite ตัวไฟล์รูปเก็บบนดิสก์ API key อยู่ที่ backend เท่านั้น ตอน dev ให้ Vite proxy `/api` ไปที่ backend หน้าเว็บจึงไม่ต้องรู้ที่อยู่ของ backend

**Tech Stack:** Python ≥ 3.10, FastAPI, Uvicorn, python-multipart, Pillow, anthropic (Python SDK), python-dotenv, sqlite3 (stdlib), pytest + httpx · Node ≥ 20, Vite, React, react-router-dom, chart.js + react-chartjs-2, lucide-react, Vitest + @testing-library/react + jsdom

**Spec:** [docs/superpowers/specs/2026-12-14-qrcal-requirements.md](../specs/2026-12-14-qrcal-requirements.md) · UI: [docs/assets/ui-reference.png](../../assets/ui-reference.png)

## Global Constraints

- ไฟล์ที่รับมีแค่ JPG, JPEG, PNG และต้องไม่เกิน **10 MB** ข้อความในหน้าเว็บใช้ว่า "รองรับไฟล์ JPG, JPEG, PNG (ขนาดไม่เกิน 10 MB)"
- ต้องตรวจชนิดไฟล์จากเนื้อหาจริงด้วย Pillow ห้ามเชื่อแค่นามสกุลไฟล์
- ก่อนส่งให้ Claude ต้องหมุนรูปตาม EXIF ย่อด้านยาวสุดให้ไม่เกิน **1568 px** แปลงเป็น RGB JPEG quality 85 เพราะ Claude รับรูปได้ไม่เกินประมาณ 5 MB ต่อรูป
- Model เริ่มต้นคือ `claude-opus-5-5` ใช้ `output_config.effort` = `"medium"` และเปลี่ยนได้ผ่าน env `QRCAL_MODEL` / `QRCAL_EFFORT` ห้ามส่ง `thinking: disabled` และห้ามส่ง `budget_tokens` เพราะ model นี้ตอบ 400
- เปิด server-side refusal fallback: `betas=["server-side-fallback-2026-07-01"]`, `fallbacks="default"`
- API key อ่านจาก `backend/.env` หรือจาก `ant auth login` ห้ามอยู่ในโค้ด frontend ห้าม commit และต้องใส่ `.env` ไว้ใน `.gitignore`
- ค่าโภชนาการทุกจุดต้องมีคำว่า "โดยประมาณ" และทุกหน้าที่แสดงผลต้องมีหมายเหตุข้อจำกัด ใช้ข้อความ: "หมายเหตุ: ค่าทางโภชนาการเป็นการประเมินโดยประมาณจากภาพถ่าย อาจมีความคลาดเคลื่อนตามปริมาณและวิธีการปรุงจริง ไม่ใช่คำแนะนำทางการแพทย์"
- ข้อความ UI ทั้งหมดเป็นภาษาไทย แสดงวันที่แบบ พ.ศ. เช่น `13 ธ.ค. 2569 20:15` (locale `th-TH`)
- สีหลักตาม mockup: primary `#2E7D32`, primary-dark `#1B5E20`, พื้นหลัง `#F4F9F1`, เส้นขอบการ์ด `#E3EEDC` · สีสารอาหาร: โปรตีน `#4CAF50`, คาร์บ `#F5C518`, ไขมัน `#F2646B` · ฟอนต์ Google "Prompt" (400/500/600/700)
- Responsive: จอ ≥ 1200px วาง 3 คอลัมน์ตาม mockup ช่วง 768–1199px เป็น 2 คอลัมน์ และ < 768px เป็นคอลัมน์เดียว sidebar กลายเป็นแถบเมนูด้านล่าง
- กระดิ่งแจ้งเตือนและเมนู "ผู้ใช้" เป็นแค่ของตกแต่ง ไม่มีระบบล็อกอินในเวอร์ชันนี้

## Review Focus

1. **รูปที่ไม่ใช่อาหาร** เช่นรูปแมวหรือภาพหน้าจอ ต้องได้ข้อความ "ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร" และห้ามบันทึกลงฐานข้อมูลหรือดิสก์ (Task 5)
2. **ไฟล์ปลอมนามสกุล** เช่น `.jpg` ที่ข้างในเป็น PDF หรือไฟล์เสีย ต้องได้ 400 `invalid_image` ห้ามได้ 500 (Task 2)
3. **รูปจากมือถือขนาดใหญ่** (ประมาณ 8 MB, 4000×3000 px, EXIF orientation=6) หลังย่อต้องเล็กกว่า 1568 px และหมุนถูกด้าน (Task 2)
4. **AI ตอบสารอาหารเป็น 0 ทั้งหมด** เช่นน้ำเปล่า กราฟต้องไม่หารด้วยศูนย์และเปอร์เซ็นต์เป็น 0 ทั้งหมด (Task 8)
5. **กดบันทึกซ้ำหรือลบรายการที่ถูกลบไปแล้ว** การบันทึกต้อง idempotent การลบซ้ำต้องได้ 404 และไฟล์รูปต้องถูกลบจากดิสก์ด้วย (Task 3, Task 5)

---

## File Structure

```
.gitignore                      # .env, data/, node_modules, __pycache__, dist
README.md                       # วิธีติดตั้ง/รัน (Task 10)
backend/
  requirements.txt
  .env.example                  # ANTHROPIC_API_KEY=, QRCAL_MODEL=, QRCAL_EFFORT=
  app/
    __init__.py
    config.py                   # Settings dataclass อ่านจาก env
    main.py                     # create_app(), CORS, include routers, startup purge
    errors.py                   # ApiError + error codes/ข้อความไทย
    image_utils.py              # validate + normalize รูป
    schemas.py                  # FoodAnalysis (AI output), AnalysisRecord (API)
    analyzer.py                 # FoodAnalyzer protocol + ClaudeFoodAnalyzer
    db.py                       # SQLite repository
    routes/
      __init__.py
      analyze.py                # POST /api/analyze
      history.py                # /api/history*, /api/images/{id}
  tests/
    conftest.py                 # tmp settings, FakeAnalyzer, TestClient
    test_image_utils.py
    test_db.py
    test_analyzer.py
    test_routes.py
frontend/
  package.json, vite.config.js, index.html
  src/
    main.jsx, App.jsx           # router + layout
    styles/tokens.css, styles/global.css
    api/client.js               # fetch wrappers + ApiError
    utils/nutrition.js          # macroPercentages, formatNumber
    utils/date.js               # formatThaiDateTime
    components/
      layout/Sidebar.jsx, Topbar.jsx, Layout.jsx (+ .module.css)
      Hero.jsx
      analyzer/Analyzer.jsx     # state machine ของการอัปโหลด→วิเคราะห์→บันทึก
      analyzer/UploadDropzone.jsx
      analyzer/ImagePreview.jsx
      analyzer/ResultSummary.jsx
      nutrition/NutritionCard.jsx
      nutrition/MacroChart.jsx
      nutrition/Disclaimer.jsx
      history/RecentHistory.jsx
      history/HistoryList.jsx
      AboutCard.jsx
      Alert.jsx
    pages/HomePage.jsx, AnalyzePage.jsx, HistoryPage.jsx, HistoryDetailPage.jsx, AboutPage.jsx
    test/setup.js
    __tests__/nutrition.test.js, date.test.js, client.test.js, UploadDropzone.test.jsx, Analyzer.test.jsx
```

## API Contract (ใช้ร่วมกันทุก Task)

`AnalysisRecord` (JSON):
```json
{ "id": 1, "created_at": "2026-12-13T13:15:00Z", "saved": false,
  "image_url": "/api/images/1",
  "food_name_th": "ข้าวกะเพราไก่ไข่ดาว", "food_name_en": "Basil chicken with fried egg on rice",
  "confidence": 0.95, "portion_description_th": "1 จาน", "portion_grams": 400,
  "calories_kcal": 620, "protein_g": 33.0, "carbs_g": 72.0, "fat_g": 22.0 }
```

| Method | Path | สำเร็จ | Error |
|---|---|---|---|
| GET | `/api/health` | 200 `{"status":"ok"}` | – |
| POST | `/api/analyze` (multipart field `file`) | 201 `AnalysisRecord` (`saved=false`) | 415, 413, 400, 422 `not_food`, 422 `ai_refused`, 503, 504, 502 |
| POST | `/api/history/{id}/save` | 200 `AnalysisRecord` (`saved=true`) ซ้ำได้ | 404 |
| GET | `/api/history?limit=N` | 200 `AnalysisRecord[]` เฉพาะ `saved=true` ใหม่สุดก่อน | – |
| GET | `/api/history/{id}` | 200 `AnalysisRecord` | 404 |
| DELETE | `/api/history/{id}` | 204 + ลบไฟล์รูป | 404 |
| GET | `/api/images/{id}` | 200 `image/jpeg` | 404 |

Error body: `{"detail": {"code": "<code>", "message": "<ข้อความไทย>"}}`

| code | HTTP | message |
|---|---|---|
| `unsupported_type` | 415 | รองรับเฉพาะไฟล์ JPG, JPEG และ PNG |
| `file_too_large` | 413 | ไฟล์มีขนาดเกิน 10 MB |
| `invalid_image` | 400 | ไม่สามารถอ่านไฟล์ภาพได้ กรุณาลองไฟล์อื่น |
| `not_food` | 422 | ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร |
| `ai_refused` | 422 | AI ไม่สามารถวิเคราะห์ภาพนี้ได้ กรุณาลองภาพอื่น |
| `ai_not_configured` | 503 | ระบบ AI ยังไม่ได้ตั้งค่า กรุณาติดต่อผู้ดูแล |
| `ai_timeout` | 504 | AI ใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง |
| `ai_error` | 502 | เกิดข้อผิดพลาดในการวิเคราะห์ กรุณาลองใหม่อีกครั้ง |
| `not_found` | 404 | ไม่พบข้อมูลที่ต้องการ |

Flow การบันทึก: `/api/analyze` สร้างแถวที่ `saved=0` ไว้ก่อน เมื่อผู้ใช้กด "บันทึกผล" จึงเรียก `/save` ส่วนแถวที่ยังไม่บันทึกและเก่ากว่า 24 ชม. จะถูกลบพร้อมไฟล์ตอน app startup (ผมเลือกเอง เพื่อไม่ต้องเชื่อผลวิเคราะห์ที่ client ส่งกลับมา)

---

### Task 1: โครงโปรเจกต์ + backend skeleton

**Files:**
- Create: `.gitignore`, `backend/requirements.txt`, `backend/.env.example`, `backend/app/__init__.py`, `backend/app/config.py`, `backend/app/errors.py`, `backend/app/main.py`, `backend/tests/conftest.py`, `backend/tests/test_routes.py`

**Interfaces:**
- Produces:
  - `Settings` (frozen dataclass): `db_path: Path`, `upload_dir: Path`, `model: str = "claude-opus-5-5"`, `effort: str = "medium"`, `cors_origins: list[str] = ["http://localhost:5173"]`, `max_upload_bytes: int = 10 * 1024 * 1024`; `load_settings() -> Settings` อ่าน env `QRCAL_DB_PATH` (default `backend/data/qrcal.db`), `QRCAL_UPLOAD_DIR` (default `backend/data/uploads`), `QRCAL_MODEL`, `QRCAL_EFFORT`, `QRCAL_CORS_ORIGINS` (คั่นด้วย comma) หลัง `load_dotenv()`
  - `ApiError(Exception)`: `__init__(self, code: str)` ดึง status และ message จากตาราง error ด้านบน; `ERRORS: dict[str, tuple[int, str]]`
  - `create_app(settings: Settings | None = None, analyzer: FoodAnalyzer | None = None) -> FastAPI` เก็บไว้ใน `app.state.settings` / `app.state.analyzer` ลงทะเบียน exception handler ของ `ApiError` ให้คืน error body ตามรูปแบบที่กำหนด สร้าง `upload_dir` ถ้ายังไม่มี และมี `app = create_app()` ระดับ module ไว้ให้ uvicorn เรียก
  - `conftest.py` fixtures: `settings(tmp_path) -> Settings`, `client(settings) -> TestClient`

- [ ] **Step 1:** `git init` ที่ root แล้วเขียน `.gitignore` ให้ครอบ `.env`, `backend/data/`, `node_modules/`, `__pycache__/`, `.venv/`, `frontend/dist/`, `.DS_Store`
- [ ] **Step 2:** เขียน `requirements.txt`: `fastapi`, `uvicorn[standard]`, `python-multipart`, `pillow`, `anthropic`, `python-dotenv`, `pytest`, `httpx` จากนั้นสร้าง venv `backend/.venv` และ `pip install -r requirements.txt`
- [ ] **Step 3: เขียน test ที่ fail**

```python
def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}

def test_api_error_shape(client):
    r = client.get("/api/history/999")
    assert r.status_code == 404
    assert r.json() == {"detail": {"code": "not_found", "message": "ไม่พบข้อมูลที่ต้องการ"}}
```
(`test_api_error_shape` จะผ่านหลังจบ Task 5 ระหว่างนี้ให้ mark `@pytest.mark.xfail(strict=True)` ไว้ แล้วเอา mark ออกใน Task 5)

- [ ] **Step 4:** รัน `cd backend && .venv/bin/pytest -q` ต้องได้ FAIL เพราะยังไม่มี `create_app`
- [ ] **Step 5:** เขียน `config.py`, `errors.py`, `main.py` ให้มี `GET /api/health`
- [ ] **Step 6:** รัน `.venv/bin/pytest -q` ต้องได้ `1 passed, 1 xfailed`
- [ ] **Step 7:** Commit `chore: scaffold QRCal backend`

---

### Task 2: ตรวจและย่อรูป (FR-01, Security, Review Focus 2–3)

**Files:**
- Create: `backend/app/image_utils.py`, `backend/tests/test_image_utils.py`

**Interfaces:**
- Consumes: `ApiError` (Task 1)
- Produces: `normalize_image(data: bytes, max_bytes: int) -> bytes` คืนเป็น JPEG ที่ด้านยาวสุด ≤ 1568 ถ้าข้อมูลผิดจะ raise `ApiError("file_too_large" | "unsupported_type" | "invalid_image")`; `MAX_EDGE = 1568`

- [ ] **Step 1: เขียน test ที่ fail** (สร้างรูปในเทสต์ด้วย Pillow)

```python
def test_png_with_alpha_becomes_rgb_jpeg():
    out = normalize_image(make_png(200, 100, mode="RGBA"), MAX)
    img = Image.open(io.BytesIO(out))
    assert img.format == "JPEG" and img.mode == "RGB" and img.size == (200, 100)

def test_large_image_downscaled_keeps_ratio():
    img = Image.open(io.BytesIO(normalize_image(make_jpeg(4000, 3000), MAX)))
    assert img.size == (1568, 1176)

def test_exif_orientation_applied():   # orientation=6 → หมุน 90°
    img = Image.open(io.BytesIO(normalize_image(make_jpeg(400, 200, orientation=6), MAX)))
    assert img.size == (200, 400)

def test_over_limit_rejected():
    with pytest.raises(ApiError) as e: normalize_image(b"x" * (MAX + 1), MAX)
    assert e.value.code == "file_too_large"

def test_gif_rejected():
    with pytest.raises(ApiError) as e: normalize_image(make_gif(), MAX)
    assert e.value.code == "unsupported_type"

def test_fake_jpg_rejected():
    with pytest.raises(ApiError) as e: normalize_image(b"%PDF-1.4 not an image", MAX)
    assert e.value.code == "invalid_image"
```

- [ ] **Step 2:** รัน `.venv/bin/pytest tests/test_image_utils.py -q` ต้องได้ FAIL (import error)
- [ ] **Step 3:** เขียน `normalize_image` ให้ทำตามลำดับ: เช็กขนาด → `Image.open` (ถ้าเป็น `UnidentifiedImageError` ให้ raise `invalid_image`) → `img.format` ต้องอยู่ใน `{"JPEG","PNG"}` → `img.load()` (ถ้า error ให้ raise `invalid_image`) → `ImageOps.exif_transpose` → `convert("RGB")` → `thumbnail((1568,1568))` → `save(format="JPEG", quality=85)`
- [ ] **Step 4:** รันเทสต์ ต้องได้ `6 passed`
- [ ] **Step 5:** Commit `feat(backend): validate and normalize uploaded images`

---

### Task 3: ฐานข้อมูล SQLite (FR-05)

**Files:**
- Create: `backend/app/schemas.py`, `backend/app/db.py`, `backend/tests/test_db.py`

**Interfaces:**
- Produces:
  - `FoodAnalysis(BaseModel)` (output ของ AI ห้ามใส่ Field constraints): `is_food: bool`, `food_name_th: str`, `food_name_en: str`, `confidence: float`, `portion_description_th: str`, `portion_grams: int`, `calories_kcal: float`, `protein_g: float`, `carbs_g: float`, `fat_g: float`
  - `AnalysisRecord(BaseModel)`: ทุก field ตาม API Contract (`created_at: datetime`, `saved: bool`, `image_url: str`)
  - `class Repository`: `__init__(self, db_path: Path)` เปิด connection ใหม่ทุก method (`sqlite3.connect`, `row_factory=sqlite3.Row`) และสร้างตารางถ้ายังไม่มี
    - `insert(self, a: FoodAnalysis, image_filename: str, now: datetime | None = None) -> int`
    - `get(self, id: int) -> AnalysisRecord | None`
    - `mark_saved(self, id: int) -> AnalysisRecord | None`
    - `list_saved(self, limit: int | None = None) -> list[AnalysisRecord]` เรียงตาม `created_at DESC, id DESC`
    - `delete(self, id: int) -> str | None` คืนชื่อไฟล์รูปเพื่อให้ caller ลบ ถ้าไม่พบคืน `None`
    - `image_filename(self, id: int) -> str | None`
    - `purge_unsaved(self, older_than: datetime) -> list[str]`
- ตาราง `analyses`: `id INTEGER PK AUTOINCREMENT, created_at TEXT (ISO UTC), saved INTEGER DEFAULT 0, image_filename TEXT`, และคอลัมน์ทุกตัวของ `FoodAnalysis` ยกเว้น `is_food`
- `image_url` = `f"/api/images/{id}"`

- [ ] **Step 1: เขียน test ที่ fail**

```python
def test_insert_then_get_unsaved(repo, sample):
    rec = repo.get(repo.insert(sample, "a.jpg"))
    assert rec.saved is False and rec.food_name_th == "ข้าวกะเพราไก่ไข่ดาว" and rec.image_url.endswith(f"/{rec.id}")

def test_list_saved_only_newest_first(repo, sample):
    a = repo.insert(sample, "a.jpg", now=T0); b = repo.insert(sample, "b.jpg", now=T0 + HOUR)
    repo.insert(sample, "c.jpg")            # ไม่ได้บันทึก
    repo.mark_saved(a); repo.mark_saved(b)
    assert [r.id for r in repo.list_saved()] == [b, a]
    assert [r.id for r in repo.list_saved(limit=1)] == [b]

def test_mark_saved_idempotent(repo, sample):
    i = repo.insert(sample, "a.jpg"); repo.mark_saved(i)
    assert repo.mark_saved(i).saved is True
    assert repo.mark_saved(9999) is None

def test_delete_returns_filename_then_none(repo, sample):
    i = repo.insert(sample, "a.jpg")
    assert repo.delete(i) == "a.jpg" and repo.delete(i) is None and repo.get(i) is None

def test_purge_unsaved_keeps_saved(repo, sample):
    old = repo.insert(sample, "old.jpg", now=T0); kept = repo.insert(sample, "kept.jpg", now=T0)
    repo.mark_saved(kept)
    assert repo.purge_unsaved(T0 + HOUR) == ["old.jpg"]
    assert repo.get(kept) is not None and repo.get(old) is None
```
(`sample` = FoodAnalysis ข้าวกะเพราไก่ไข่ดาว 620 kcal, 33/72/22 g, 400 g, 0.95)

- [ ] **Step 2:** รัน `.venv/bin/pytest tests/test_db.py -q` ต้องได้ FAIL
- [ ] **Step 3:** เขียน `schemas.py` และ `db.py` ทุก query ใช้ `?` placeholders
- [ ] **Step 4:** รันเทสต์ ต้องได้ `5 passed`
- [ ] **Step 5:** Commit `feat(backend): sqlite repository for analyses`

---

### Task 4: ตัววิเคราะห์ด้วย Claude Vision (FR-02, FR-03)

**Files:**
- Create: `backend/app/analyzer.py`, `backend/tests/test_analyzer.py`

**Interfaces:**
- Consumes: `FoodAnalysis` (Task 3), `ApiError` (Task 1), `Settings` (Task 1)
- Produces:
  - `class FoodAnalyzer(Protocol)`: `async def analyze(self, image_jpeg: bytes) -> FoodAnalysis`
  - `class ClaudeFoodAnalyzer`: `__init__(self, settings: Settings, client: anthropic.AsyncAnthropic | None = None)` ถ้าไม่ได้ส่ง client มาจะสร้าง `AsyncAnthropic(timeout=60.0)` เอง และถ้าไม่มี credentials ต้องไม่ crash ตอน startup แต่ให้ `analyze` raise `ApiError("ai_not_configured")` แทน (SDK อาจเพิ่งฟ้องเรื่อง credentials ตอนส่ง request ให้เช็กว่า exception ที่ได้จริงเป็นชนิดไหนด้วยการรันโดยไม่มี key แล้ว map ชนิดนั้นด้วย)
  - `SYSTEM_PROMPT: str`

- [ ] **Step 1: เขียน test ที่ fail** โดยใช้ `FakeClient` ที่มี `beta.messages.parse = AsyncMock(...)` คืนอ็อบเจกต์ `SimpleNamespace(stop_reason=..., parsed_output=...)`

```python
async def test_returns_parsed_output_and_sends_image(fake_client, sample):
    fake_client.beta.messages.parse.return_value = ok(sample)
    result = await ClaudeFoodAnalyzer(settings, fake_client).analyze(b"jpegbytes")
    assert result == sample
    kw = fake_client.beta.messages.parse.call_args.kwargs
    assert kw["model"] == "claude-opus-5-5" and kw["output_format"] is FoodAnalysis
    assert kw["output_config"] == {"effort": "medium"} and kw["fallbacks"] == "default"
    img = kw["messages"][0]["content"][0]
    assert img["type"] == "image" and img["source"]["media_type"] == "image/jpeg"

async def test_confidence_clamped(fake_client, sample):   # AI ตอบ 1.4 หรือ -0.2
    fake_client.beta.messages.parse.return_value = ok(sample.model_copy(update={"confidence": 1.4}))
    assert (await analyzer.analyze(b"x")).confidence == 1.0

async def test_negative_macros_clamped_to_zero(...): ...  # calories/protein/carbs/fat < 0 → 0

async def test_refusal_maps_to_ai_refused(...):       # stop_reason == "refusal" → ApiError.code == "ai_refused"
async def test_timeout_maps_to_ai_timeout(...):       # side_effect=anthropic.APITimeoutError(request=httpx.Request("POST","https://x"))
async def test_auth_error_maps_to_not_configured(...): # anthropic.AuthenticationError → "ai_not_configured"
async def test_other_api_error_maps_to_ai_error(...):  # anthropic.APIConnectionError / APIStatusError(500) → "ai_error"
```
(ตั้ง `asyncio_mode = auto` ด้วยการเพิ่ม `pytest-asyncio` ลงใน requirements และสร้าง `backend/pytest.ini`)

- [ ] **Step 2:** รัน `.venv/bin/pytest tests/test_analyzer.py -q` ต้องได้ FAIL
- [ ] **Step 3:** เขียน `ClaudeFoodAnalyzer.analyze` ให้เรียก `client.beta.messages.parse(model=settings.model, max_tokens=16000, system=SYSTEM_PROMPT, messages=[{"role":"user","content":[image_base64_block, {"type":"text","text":"วิเคราะห์อาหารในภาพนี้"}]}], output_format=FoodAnalysis, output_config={"effort": settings.effort}, betas=["server-side-fallback-2026-07-01"], fallbacks="default")` ห้ามส่ง `thinking` และ `temperature` เช็ก `stop_reason == "refusal"` ก่อนอ่าน `parsed_output` แล้ว clamp `confidence` ให้อยู่ใน [0,1] และค่าสารอาหารต้อง ≥ 0 ส่วน exception ให้จับเรียงจากเฉพาะเจาะจงไปกว้าง: `AuthenticationError`/`PermissionDeniedError` → `APITimeoutError` → `APIStatusError` → `APIConnectionError`
  - ก่อนเขียนให้เช็กว่า SDK ที่ติดตั้งมี `client.beta.messages.parse` ที่รับ `fallbacks` ได้ (`python -c "import anthropic,inspect; print(inspect.signature(anthropic.AsyncAnthropic().beta.messages.parse))"`) ถ้าไม่รองรับให้ใช้ `client.messages.parse` และตัด `betas`/`fallbacks` ทิ้ง พร้อมแก้ assertion ในเทสต์ให้ตรง
  - `SYSTEM_PROMPT` (ภาษาอังกฤษ) ต้องบอกให้: ระบุอาหารหลักในภาพ ตั้ง `food_name_th` เป็นชื่อเมนูภาษาไทยที่คนไทยเรียก ประเมินปริมาณจากขนาดภาชนะ และประเมินโภชนาการของ "ทั้งปริมาณที่เห็นในภาพ" ถ้าในภาพไม่มีอาหารหรือเครื่องดื่ม ให้ตั้ง `is_food=false` และใส่ค่าตัวเลขเป็น 0 ส่วน `confidence` คือความมั่นใจในการระบุชนิดอาหาร (0–1)
- [ ] **Step 4:** รันเทสต์ ต้องได้ `7 passed`
- [ ] **Step 5:** Smoke test กับ API จริง (มีค่าใช้จ่ายเล็กน้อย ให้รันครั้งเดียว ต้องมี credentials ก่อน): `.venv/bin/python -m app.analyzer path/to/food.jpg` ใช้ `if __name__ == "__main__"` เรียก `normalize_image` → `analyze` แล้ว print ผล ต้องได้ชื่อเมนูไทยที่สมเหตุสมผล
- [ ] **Step 6:** Commit `feat(backend): Claude vision food analyzer`

---

### Task 5: API routes (FR-01–FR-05, Reliability)

**Files:**
- Create: `backend/app/routes/__init__.py`, `backend/app/routes/analyze.py`, `backend/app/routes/history.py`
- Modify: `backend/app/main.py` (include routers, สร้าง `Repository` เก็บใน `app.state.repo`, สร้าง `ClaudeFoodAnalyzer` ถ้าไม่ได้ส่ง analyzer มา, startup purge unsaved > 24 ชม. และลบไฟล์ตาม)
- Modify: `backend/tests/conftest.py` (เพิ่ม `FakeAnalyzer(result: FoodAnalysis | ApiError)`), `backend/tests/test_routes.py`

**Interfaces:**
- Consumes: `normalize_image` (Task 2), `Repository` (Task 3), `FoodAnalyzer` (Task 4)
- Produces: endpoints ตาม API Contract ไฟล์รูปบันทึกเป็น `{upload_dir}/{uuid4().hex}.jpg`

- [ ] **Step 1: เขียน test ที่ fail**

```python
def test_analyze_success_creates_unsaved_record(client_with(sample), jpeg):
    r = client.post("/api/analyze", files={"file": ("food.jpg", jpeg, "image/jpeg")})
    assert r.status_code == 201
    body = r.json(); assert body["saved"] is False and body["calories_kcal"] == 620
    assert client.get(body["image_url"]).headers["content-type"] == "image/jpeg"
    assert client.get("/api/history").json() == []

def test_not_food_returns_422_and_stores_nothing(client_with(sample(is_food=False)), jpeg, settings):
    r = client.post("/api/analyze", files={"file": ("cat.jpg", jpeg, "image/jpeg")})
    assert r.status_code == 422 and r.json()["detail"]["code"] == "not_food"
    assert list(settings.upload_dir.iterdir()) == []

def test_analyzer_error_passthrough(client_with(ApiError("ai_timeout")), jpeg):
    assert client.post(...).status_code == 504

def test_invalid_file_400(client, ...):  # b"%PDF" ชื่อ x.jpg → 400 invalid_image
def test_missing_file_field_422(client): # ไม่ส่ง file → 422 ของ FastAPI

def test_save_list_get_delete_flow(client_with(sample), jpeg, settings):
    rid = client.post("/api/analyze", files=...).json()["id"]
    assert client.post(f"/api/history/{rid}/save").json()["saved"] is True
    assert client.post(f"/api/history/{rid}/save").status_code == 200        # idempotent
    assert [x["id"] for x in client.get("/api/history?limit=3").json()] == [rid]
    assert client.delete(f"/api/history/{rid}").status_code == 204
    assert list(settings.upload_dir.iterdir()) == []
    assert client.delete(f"/api/history/{rid}").status_code == 404
    assert client.get(f"/api/images/{rid}").status_code == 404
```
และเอา `xfail` ออกจาก `test_api_error_shape` (Task 1)

- [ ] **Step 2:** รัน `.venv/bin/pytest -q` ต้องได้ FAIL
- [ ] **Step 3:** เขียน routes ใน `/api/analyze` ให้อ่าน `await file.read(settings.max_upload_bytes + 1)` → `normalize_image` → `analyzer.analyze` → ถ้า `is_food` เป็น false ให้ raise `ApiError("not_food")` โดยยังไม่เขียนไฟล์ → เขียนไฟล์ → `repo.insert` ส่วน `/api/images/{id}` ให้ใช้ `FileResponse` โดย path มาจาก DB เท่านั้น ห้ามรับ path จาก client ทั้งนี้ `limit` ต้องเป็น int ระหว่าง 1–100
- [ ] **Step 4:** รัน `.venv/bin/pytest -q` ต้องผ่านทุกเทสต์
- [ ] **Step 5:** ทดสอบมือ: `.venv/bin/uvicorn app.main:app --reload --port 8000` → `curl -F file=@food.jpg localhost:8000/api/analyze` ต้องได้ JSON ผลวิเคราะห์
- [ ] **Step 6:** Commit `feat(backend): analyze, history and image endpoints`

---

### Task 6: Frontend scaffold, design tokens, layout (Usability, Responsive)

**Files:**
- Create: `frontend/` ด้วย `npm create vite@latest frontend -- --template react` และ `frontend/vite.config.js` (proxy `/api` → `http://localhost:8000` และ vitest `environment: "jsdom"`, `setupFiles: "src/test/setup.js"`)
- Create: `src/styles/tokens.css`, `src/styles/global.css`, `src/components/layout/{Layout,Sidebar,Topbar}.jsx` (+ `.module.css`), `src/App.jsx`, หน้า placeholder ทั้ง 5 หน้า, `src/__tests__/Layout.test.jsx`

**Interfaces:**
- Produces: routes `/` (HomePage), `/analyze`, `/history`, `/history/:id`, `/about`; CSS variables `--color-primary`, `--color-primary-dark`, `--color-bg`, `--color-border`, `--color-protein`, `--color-carbs`, `--color-fat`, `--radius-card: 20px`, `--shadow-card`
- เมนูใน sidebar มีไอคอน lucide และข้อความตาม mockup: หน้าแรก (`Home`), วิเคราะห์อาหาร (`Camera`), ประวัติการวิเคราะห์ (`Clock`), เกี่ยวกับ QRCal (`Info`) รายการที่ active เป็นปุ่มสีเขียวทึบ โลโก้คือ "QRCal" + "AI Food Nutrition Analyzer" + ไอคอนใบไม้ในกรอบสแกน

- [ ] **Step 1:** ติดตั้ง `react-router-dom chart.js react-chartjs-2 lucide-react` และ dev deps `vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom` ใส่ฟอนต์ Prompt ใน `index.html` และตั้ง `<html lang="th">`, `<title>QRCal – AI Food Nutrition Analyzer</title>`
- [ ] **Step 2: เขียน test ที่ fail**

```jsx
test("sidebar shows 4 nav items and marks current route active", () => {
  renderAt("/history");
  for (const label of ["หน้าแรก", "วิเคราะห์อาหาร", "ประวัติการวิเคราะห์", "เกี่ยวกับ QRCal"])
    expect(screen.getByRole("link", { name: label })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "ประวัติการวิเคราะห์" })).toHaveAttribute("aria-current", "page");
});
```
- [ ] **Step 3:** รัน `npx vitest run` ต้องได้ FAIL
- [ ] **Step 4:** เขียน Layout โดย desktop ใช้ sidebar กว้าง 300px ซ้าย, Topbar ขวาบนมีกระดิ่งและ avatar "ผู้ใช้" (ตกแต่งเท่านั้น), ส่วน < 768px ซ่อน sidebar และแสดง bottom nav 4 ไอคอนพร้อม label สั้น ใช้ `NavLink` เพื่อได้ `aria-current`
- [ ] **Step 5:** รัน `npx vitest run` ต้องผ่าน จากนั้นรัน `npm run dev` แล้วเปิดดูที่ 1440px และ 390px ว่า layout ตรงตาม Global Constraints
- [ ] **Step 6:** Commit `feat(frontend): scaffold layout and design tokens`

---

### Task 7: อัปโหลดและวิเคราะห์ (FR-01, FR-02, FR-04, Reliability)

**Files:**
- Create: `src/api/client.js`, `src/components/analyzer/{Analyzer,UploadDropzone,ImagePreview,ResultSummary}.jsx` (+ css), `src/components/Alert.jsx`, `src/__tests__/client.test.js`, `src/__tests__/UploadDropzone.test.jsx`, `src/__tests__/Analyzer.test.jsx`

**Interfaces:**
- Produces:
  - `client.js`: `class ApiError extends Error { code; status }`; `analyzeImage(file: File) -> Promise<AnalysisRecord>`; `saveAnalysis(id) -> Promise<AnalysisRecord>`; `listHistory(limit?) -> Promise<AnalysisRecord[]>`; `getAnalysis(id)`; `deleteAnalysis(id) -> Promise<void>` ถ้าคำตอบไม่ ok ให้ throw `ApiError` โดยใช้ `detail.message` ถ้าตอบกลับไม่ใช่ JSON หรือ network ล่มให้ใช้ข้อความ "ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์ได้ กรุณาลองใหม่อีกครั้ง" และ `code = "network"`
  - `UploadDropzone({ onFileSelected(file), onError(message) })` ตรวจที่ฝั่ง client ก่อน (MIME `image/jpeg|image/png` หรือนามสกุล `.jpg/.jpeg/.png`, ขนาด ≤ 10 MB) รองรับทั้งลากวางและปุ่ม "เลือกไฟล์ภาพ" บนมือถือ input ใช้ `accept="image/jpeg,image/png"` เพื่อให้เลือกจากกล้องได้
  - `Analyzer({ onSaved(record) })` เป็น state machine: `idle → preview → analyzing → result | error` โดยที่
    - preview: แสดงรูปจาก `URL.createObjectURL` (ต้อง revoke ตอนเปลี่ยนรูปหรือ unmount) พร้อมปุ่ม "เปลี่ยนภาพ", ไอคอนถังขยะ (กลับไป idle), และปุ่ม "เริ่มวิเคราะห์"
    - analyzing: spinner + "กำลังวิเคราะห์ด้วย AI..." ระหว่างนั้น disable ปุ่มทั้งหมด
    - result: badge "ผลการวิเคราะห์", ชื่อไทย (ตัวใหญ่), ชื่ออังกฤษ (ตัวเล็ก), pill "ความมั่นใจ: 95%", "ปริมาณโดยประมาณ 1 จาน (≈ 400 กรัม)" ตามด้วย NutritionCard + MacroChart + Disclaimer (Task 8) และปุ่ม "บันทึกผล" / "วิเคราะห์ภาพใหม่"
    - หลังบันทึก ปุ่มจะกลายเป็น "บันทึกแล้ว ✓" แบบ disabled และเรียก `onSaved`
    - error: แสดง `<Alert>` สีแดงพร้อมข้อความจาก `ApiError.message` และเก็บรูปไว้ให้กด "ลองอีกครั้ง"

- [ ] **Step 1: เขียน test ที่ fail**

```js
test("analyzeImage throws ApiError with Thai message from detail", async () => {
  mockFetch(422, { detail: { code: "not_food", message: "ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร" } });
  await expect(analyzeImage(file)).rejects.toMatchObject({ code: "not_food", status: 422, message: "ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร" });
});
test("network failure → code 'network'", ...);   // fetch rejects

test("dropzone rejects .gif and >10MB with Thai message", async () => {
  // upload gif → onError("รองรับเฉพาะไฟล์ JPG, JPEG และ PNG"); 11MB jpg → onError("ไฟล์มีขนาดเกิน 10 MB"); onFileSelected not called
});

test("analyzer: select → preview → analyze → result → save", async () => {
  // mock client: analyzeImage resolves sample; expect "ข้าวกะเพราไก่ไข่ดาว", "ความมั่นใจ: 95%"
  // click "บันทึกผล" → saveAnalysis called with id; button shows "บันทึกแล้ว"; onSaved called
});
test("analyzer shows error alert and keeps preview on failure", ...);
```
- [ ] **Step 2:** รัน `npx vitest run` ต้องได้ FAIL
- [ ] **Step 3:** เขียน components ตาม Interfaces การ์ดใช้ layout เดียวกับ mockup คือ dropzone ซ้าย, รูป preview กลาง, สรุปผลขวา และเมื่อจอ < 768px ให้เรียงเป็นแนวตั้ง
- [ ] **Step 4:** รัน `npx vitest run` ต้องผ่าน
- [ ] **Step 5:** Commit `feat(frontend): upload and analyze flow`

---

### Task 8: Dashboard โภชนาการ + กราฟ (FR-03, FR-04, Accuracy, Review Focus 4)

**Files:**
- Create: `src/utils/nutrition.js`, `src/components/nutrition/{NutritionCard,MacroChart,Disclaimer}.jsx` (+ css), `src/__tests__/nutrition.test.js`
- Modify: `src/components/analyzer/Analyzer.jsx` (แสดงสามส่วนนี้ใน state result)

**Interfaces:**
- Produces:
  - `macroPercentages({ protein_g, carbs_g, fat_g }) -> { protein: number, carbs: number, fat: number }` คิดเป็นพลังงาน (P×4, C×4, F×9) ปัดแบบ largest remainder ให้รวมได้ 100 พอดี ถ้าทุกค่าเป็น 0 ให้คืน 0 ทั้งหมด
  - `formatNumber(n, digits = 1) -> string` (`toFixed`)
  - `NutritionCard({ record })` หัวข้อ "คุณค่าทางโภชนาการ (โดยประมาณ)" มีกล่อง "พลังงาน 620 kcal" (ไอคอน `Flame`) และแถวโปรตีน/คาร์โบไฮเดรต/ไขมัน `33.0 g` (ไอคอน lucide `Drumstick`/`Wheat`/`Droplet`)
  - `MacroChart({ record })` เป็น Chart.js Doughnut (`cutout: "68%"`, legend ปิด) ตรงกลางเขียน "620 / kcal" ด้วย HTML overlay แล้วทำ legend เองทางขวาเป็น จุดสี + ชื่อ + % ใส่ `role="img"` และ `aria-label="สัดส่วนสารอาหาร: โปรตีน 21%, คาร์โบไฮเดรต 47%, ไขมัน 32%"`
  - `Disclaimer()` ใช้ข้อความหมายเหตุตาม Global Constraints + ไอคอน `Info`

- [ ] **Step 1: เขียน test ที่ fail**

```js
test("mockup values", () => expect(macroPercentages({ protein_g: 33, carbs_g: 72, fat_g: 22 })).toEqual({ protein: 21, carbs: 47, fat: 32 }));
test("sums to 100", () => { const p = macroPercentages({ protein_g: 10, carbs_g: 10, fat_g: 10 }); expect(p.protein + p.carbs + p.fat).toBe(100); });
test("all zero → zeros", () => expect(macroPercentages({ protein_g: 0, carbs_g: 0, fat_g: 0 })).toEqual({ protein: 0, carbs: 0, fat: 0 }));
test("MacroChart aria-label lists percentages", ...); // mock react-chartjs-2 Doughnut ใน jsdom
```
- [ ] **Step 2:** รัน `npx vitest run src/__tests__/nutrition.test.js` ต้องได้ FAIL
- [ ] **Step 3:** เขียน util และ components ลงทะเบียน `ArcElement, Tooltip` กับ Chart.js ถ้าทุกค่าเป็น 0 ให้วาดวงสีเทา `#E5E7EB` แทน
- [ ] **Step 4:** รัน `npx vitest run` ต้องผ่าน
- [ ] **Step 5:** Commit `feat(frontend): nutrition dashboard and macro chart`

---

### Task 9: ประวัติการวิเคราะห์ (FR-05)

**Files:**
- Create: `src/utils/date.js`, `src/components/history/{RecentHistory,HistoryList}.jsx` (+ css), `src/__tests__/date.test.js`, `src/__tests__/HistoryList.test.jsx`
- Modify: `src/pages/HistoryPage.jsx`, `src/pages/HistoryDetailPage.jsx`

**Interfaces:**
- Consumes: `listHistory`, `getAnalysis`, `deleteAnalysis` (Task 7), `NutritionCard`/`MacroChart`/`Disclaimer` (Task 8)
- Produces:
  - `formatThaiDateTime(iso: string, timeZone = "Asia/Bangkok") -> string` ใช้ `Intl.DateTimeFormat("th-TH", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false, timeZone })`
  - `RecentHistory({ items, onViewAll })` หัวข้อ "ประวัติล่าสุด" + ลิงก์ "ดูทั้งหมด >" แสดง 3 รายการ แต่ละรายการมี thumbnail, ชื่อ, "620 kcal" สีเขียว, และวันที่พร้อมไอคอนปฏิทิน ถ้าว่างให้แสดง "ยังไม่มีประวัติการวิเคราะห์"
  - `HistoryList({ items, onDelete(id) })` เมนู ⋮ ของแต่ละรายการมี "ดูรายละเอียด" และ "ลบ" การยืนยันลบทำเป็น popover ในหน้าเอง ("ยืนยันการลบ?" ยกเลิก/ลบ) ห้ามใช้ `window.confirm` ถ้าลบสำเร็จให้เอาออกจากรายการทันที ถ้าได้ 404 ก็เอาออกเหมือนกัน
  - `HistoryPage` เป็น grid ของทุกรายการ ส่วน `HistoryDetailPage` แสดงรูป + ResultSummary + NutritionCard + MacroChart + Disclaimer + ปุ่มลบ (ลบแล้วกลับไปที่ `/history`)

- [ ] **Step 1: เขียน test ที่ fail**

```js
test("thai buddhist date", () => {
  const s = formatThaiDateTime("2026-12-13T13:15:00Z");
  expect(s).toContain("13"); expect(s).toContain("ธ.ค."); expect(s).toContain("2569"); expect(s).toContain("20:15");
});
test("delete asks for inline confirm then calls onDelete", async () => { /* click ⋮ → ลบ → ยืนยันการลบ? → ลบ → onDelete(1) */ });
test("empty state text", ...);
```
- [ ] **Step 2:** รัน `npx vitest run` ต้องได้ FAIL
- [ ] **Step 3:** เขียน components และหน้า ใช้ `loading="lazy"` กับ thumbnail
- [ ] **Step 4:** รัน `npx vitest run` ต้องผ่าน
- [ ] **Step 5:** Commit `feat(frontend): analysis history`

---

### Task 10: หน้าแรกตาม mockup, หน้าเกี่ยวกับ, README, ตรวจทั้งระบบ

**Files:**
- Create: `src/components/Hero.jsx`, `src/components/AboutCard.jsx` (+ css), `README.md`
- Modify: `src/pages/HomePage.jsx`, `src/pages/AnalyzePage.jsx`, `src/pages/AboutPage.jsx`

**Interfaces:**
- Consumes: `Analyzer`, `RecentHistory`, `listHistory`
- Produces:
  - `HomePage` ประกอบด้วย Hero ("QRCal" / "วิเคราะห์โภชนาการอาหารด้วย AI" / "อัปโหลดภาพอาหาร แล้วให้ AI ช่วยระบุประเภทอาหาร และประเมินคุณค่าทางโภชนาการให้คุณได้ทันที") ด้านล่างเป็น grid ที่มี `Analyzer` ซ้าย ส่วนขวาเป็น `RecentHistory(limit 3)` + `AboutCard` เมื่อ `onSaved` ถูกเรียกให้โหลด recent ใหม่
  - ภาพประกอบใน Hero ทำด้วย SVG/CSS: กรอบมือถือสีเขียวที่มีมุมสแกน + การ์ดลอยสี่แถว Calories/Protein/Carbs/Fat + ใบไม้ตกแต่ง ไม่ใช้รูปภาพจากภายนอก ส่วนชามสลัดใน sidebar และหุ่น mascot ใน AboutCard ให้ใช้ SVG แบบเรียบง่ายหรือละไว้ (ผมเลือกเอง เพราะ mockup เป็นภาพวาดที่ไม่มีไฟล์ต้นฉบับ)
  - `AnalyzePage` = `Analyzer` เต็มความกว้าง ส่วน `AboutPage` อธิบายว่าระบบทำอะไร ใช้ AI อะไร ข้อจำกัด (ตามหัวข้อ 5 ใน spec) และความเป็นส่วนตัว (รูปเก็บบนเครื่องเซิร์ฟเวอร์และส่งให้ Anthropic เพื่อวิเคราะห์เท่านั้น)
  - `README.md` ให้เขียนขั้นตอน setup backend (venv, `pip install`, ตั้ง credentials `ant auth login   # or set ANTHROPIC_API_KEY in backend/.env`, `uvicorn app.main:app --reload --port 8000`), frontend (`npm install`, `npm run dev`), วิธีรันเทสต์ และ env vars ทั้งหมด

- [ ] **Step 1:** เขียน `HomePage` ให้ได้ layout แบบ mockup แล้วเปิดเทียบกับ `docs/assets/ui-reference.png` ที่ 1536px
- [ ] **Step 2:** รันเทสต์ทั้งหมด `cd backend && .venv/bin/pytest -q` และ `cd frontend && npx vitest run && npm run build` ทั้งหมดต้องผ่านโดยไม่มี error
- [ ] **Step 3:** End-to-end ด้วยมือ (backend + frontend รันจริง) ให้ทำครบทุกข้อ:
  - รูปกะเพรา/ส้มตำ/ข้าวมันไก่ ต้องได้ชื่อเมนูไทยที่ถูก กราฟแสดง และรวมได้ 100%
  - รูปแมว ต้องขึ้น "ไม่พบอาหารในภาพ..."
  - ไฟล์ `.gif` และไฟล์ 12 MB ต้องถูกปฏิเสธตั้งแต่ฝั่ง client
  - หยุด backend แล้วกดวิเคราะห์ ต้องขึ้นข้อความเชื่อมต่อไม่ได้ และหน้าเว็บไม่ค้าง
  - บันทึก → ขึ้นในประวัติล่าสุด → ลบในหน้า History → หายจากทั้งสองที่
  - จอกว้าง 390px ต้องใช้งานได้ครบ เห็น bottom nav และไม่มี horizontal scroll
  - `grep -r "sk-ant" frontend/src frontend/dist` ต้องไม่เจออะไร
- [ ] **Step 4:** Commit `feat: home page, about page and README`

---

## Spec coverage

| Requirement | Task |
|---|---|
| FR-01 อัปโหลด/ชนิดไฟล์/preview | 2, 7 |
| FR-02 วิเคราะห์ด้วย AI | 4, 5, 7 |
| FR-03 kcal/โปรตีน/คาร์บ/ไขมัน/ปริมาณ | 4, 8 |
| FR-04 Dashboard + กราฟ | 7, 8, 10 |
| FR-05 บันทึก/ดู/ลบ | 3, 5, 9 |
| Usability / Responsive | 6, 7, 10 |
| Performance (ย่อรูป, effort medium, loading state) | 2, 4, 7 |
| Security (key อยู่ที่ backend, ตรวจไฟล์, ไม่รับ path จาก client) | 1, 2, 5, 10 |
| Reliability (ข้อความ error ไทยทุกกรณี) | 1, 5, 7 |
| Accuracy (คำว่าโดยประมาณ + หมายเหตุ) | 8, 10 |
