"""API errors with stable codes and Thai user-facing messages."""
from __future__ import annotations

ERRORS: dict[str, tuple[int, str]] = {
    "unsupported_type": (415, "รองรับเฉพาะไฟล์ JPG, JPEG และ PNG"),
    "file_too_large": (413, "ไฟล์มีขนาดเกิน 10 MB"),
    "invalid_image": (400, "ไม่สามารถอ่านไฟล์ภาพได้ กรุณาลองไฟล์อื่น"),
    "not_food": (422, "ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร"),
    "ai_unavailable": (503, "โมเดล AI ยังไม่พร้อมใช้งาน กรุณาลองใหม่อีกครั้งในอีกสักครู่"),
    "ai_error": (502, "เกิดข้อผิดพลาดในการวิเคราะห์ กรุณาลองใหม่อีกครั้ง"),
    "not_found": (404, "ไม่พบข้อมูลที่ต้องการ"),
}


class ApiError(Exception):
    def __init__(self, code: str):
        self.code = code
        self.status_code, self.message = ERRORS[code]
        super().__init__(f"{code}: {self.message}")
