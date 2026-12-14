export const sample = {
  id: 1,
  created_at: '2026-12-13T13:15:00Z',
  saved: false,
  image_url: '/api/images/1',
  food_name_th: 'ข้าวกะเพราไก่ไข่ดาว',
  food_name_en: 'Basil chicken with fried egg on rice',
  confidence: 0.95,
  portion_description_th: '1 จาน',
  portion_grams: 400,
  calories_kcal: 620,
  protein_g: 33,
  carbs_g: 72,
  fat_g: 22,
}

export function makeFile(name = 'food.jpg', type = 'image/jpeg', size = 1024) {
  const file = new File(['x'], name, { type })
  Object.defineProperty(file, 'size', { value: size })
  return file
}
