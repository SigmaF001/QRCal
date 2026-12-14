export const MAX_UPLOAD_BYTES = 10 * 1024 * 1024
export const ACCEPT = 'image/jpeg,image/png'
const ALLOWED_TYPES = ['image/jpeg', 'image/png']
const ALLOWED_EXT = /\.(jpe?g|png)$/i

/** Returns a Thai error message, or null when the file is acceptable. */
export function validateImageFile(file) {
  if (!ALLOWED_TYPES.includes(file.type) && !ALLOWED_EXT.test(file.name)) {
    return 'รองรับเฉพาะไฟล์ JPG, JPEG และ PNG'
  }
  if (file.size > MAX_UPLOAD_BYTES) return 'ไฟล์มีขนาดเกิน 10 MB'
  return null
}
