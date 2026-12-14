"""API errors with stable codes and Thai user-facing messages."""
from __future__ import annotations

ERRORS: dict[str, tuple[int, str]] = {
    "unsupported_type": (415, "รองรับเฉพาะไฟล์ JPG, JPEG และ PNG"),
    "file_too_large": (413, "ไฟล์มีขนาดเกิน 10 MB"),
    "invalid_image": (400, "ไม่สามารถอ่านไฟล์ภาพได้ กรุณาลองไฟล์อื่น"),
    "not_food": (422, "ไม่พบอาหารในภาพ กรุณาเลือกภาพอาหาร"),
    "ai_refused": (422, "AI ไม่สามารถวิเคราะห์ภาพนี้ได้ กรุณาลองภาพอื่น"),
    "ai_not_configured": (503, "ระบบ AI ยังไม่ได้ตั้งค่า กรุณาติดต่อผู้ดูแล"),
    "ai_timeout": (504, "AI ใช้เวลานานเกินไป กรุณาลองใหม่อีกครั้ง"),
    "ai_error": (502, "เกิดข้อผิดพลาดในการวิเคราะห์ กรุณาลองใหม่อีกครั้ง"),
    "not_found": (404, "ไม่พบข้อมูลที่ต้องการ"),
}


class ApiError(Exception):
    def __init__(self, code: str):
        self.code = code
        self.status_code, self.message = ERRORS[code]
        super().__init__(f"{code}: {self.message}")
