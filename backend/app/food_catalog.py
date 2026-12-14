"""Dishes the zero-shot classifier can recognise, with nutrition per typical serving.

Values are approximate figures for one typical Thai serving (street-food / food-court
portion) and are shown to users as estimates. `prompt` is the English description
CLIP compares the photo against.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FoodItem:
    key: str
    name_th: str
    name_en: str
    prompt: str
    portion_description_th: str
    portion_grams: int
    calories_kcal: float
    protein_g: float
    carbs_g: float
    fat_g: float


F = FoodItem
FOODS: tuple[FoodItem, ...] = (
    # ข้าวราดแกง / อาหารจานเดียว
    F("kaprao_egg", "ข้าวกะเพราไก่ไข่ดาว", "Basil chicken with fried egg on rice",
      "Thai stir-fried basil minced chicken with a fried egg on rice (pad kra pao)", "1 จาน", 400, 620, 30, 70, 24),
    F("kaprao", "ข้าวผัดกะเพรา", "Stir-fried basil pork on rice",
      "Thai stir-fried holy basil minced pork on rice without egg", "1 จาน", 350, 550, 25, 70, 19),
    F("khao_man_gai", "ข้าวมันไก่", "Hainanese chicken rice",
      "Thai Hainanese chicken rice with sliced boiled chicken (khao man gai)", "1 จาน", 350, 600, 28, 70, 23),
    F("khao_man_gai_tod", "ข้าวมันไก่ทอด", "Fried chicken with oily rice",
      "Thai fried chicken pieces on chicken-fat rice", "1 จาน", 350, 700, 28, 75, 32),
    F("khao_pad", "ข้าวผัด", "Thai fried rice",
      "Thai fried rice with pork, egg and a lime wedge", "1 จาน", 320, 560, 20, 75, 20),
    F("khao_kha_moo", "ข้าวขาหมู", "Stewed pork leg on rice",
      "Thai stewed pork leg on rice with pickled greens (khao kha moo)", "1 จาน", 350, 690, 30, 75, 30),
    F("khao_moo_daeng", "ข้าวหมูแดง", "Red BBQ pork on rice",
      "Thai red barbecue pork slices on rice with red gravy (khao moo daeng)", "1 จาน", 350, 540, 25, 75, 15),
    F("khao_moo_krob", "ข้าวหมูกรอบ", "Crispy pork belly on rice",
      "Thai crispy pork belly on rice", "1 จาน", 350, 680, 22, 70, 35),
    F("khao_mok_gai", "ข้าวหมกไก่", "Thai chicken biryani",
      "Thai yellow chicken biryani rice (khao mok gai)", "1 จาน", 400, 650, 28, 80, 24),
    F("khao_kluk_kapi", "ข้าวคลุกกะปิ", "Shrimp-paste fried rice",
      "Thai shrimp paste rice with sweet pork, shredded omelette and green mango (khao kluk kapi)",
      "1 จาน", 350, 550, 20, 75, 19),
    F("khao_khai_jiao", "ข้าวไข่เจียว", "Thai omelette on rice",
      "a fluffy Thai omelette on a plate of rice", "1 จาน", 300, 520, 16, 65, 21),
    F("khao_soi", "ข้าวซอยไก่", "Khao soi chicken curry noodles",
      "Northern Thai khao soi coconut curry egg noodle soup with chicken and crispy noodles", "1 ชาม", 400, 640, 30, 55, 33),
    F("jok", "โจ๊กหมู", "Rice porridge with pork",
      "Thai rice congee porridge with minced pork and egg (jok)", "1 ชาม", 350, 250, 12, 35, 7),
    F("khao_tom", "ข้าวต้มหมู", "Rice soup with pork",
      "Thai boiled rice soup with pork (khao tom)", "1 ชาม", 400, 220, 12, 30, 6),
    # เส้น
    F("pad_thai", "ผัดไทยกุ้งสด", "Pad thai with shrimp",
      "pad thai, Thai stir-fried rice noodles with shrimp, peanuts and bean sprouts", "1 จาน", 330, 590, 22, 75, 22),
    F("pad_see_ew", "ผัดซีอิ๊ว", "Pad see ew",
      "Thai pad see ew, stir-fried wide rice noodles with dark soy sauce and Chinese broccoli", "1 จาน", 330, 630, 22, 80, 24),
    F("rad_na", "ราดหน้า", "Rad na noodles in gravy",
      "Thai rad na, wide rice noodles in thick gravy with Chinese broccoli", "1 จาน", 400, 400, 16, 55, 13),
    F("boat_noodle", "ก๋วยเตี๋ยวเรือ", "Thai boat noodle soup",
      "Thai boat noodle soup with dark rich broth and meatballs", "1 ชาม", 350, 350, 18, 45, 11),
    F("noodle_soup", "ก๋วยเตี๋ยวน้ำใส", "Clear noodle soup with pork",
      "Thai clear broth rice noodle soup with pork and meatballs", "1 ชาม", 400, 330, 18, 45, 8),
    F("bamee", "บะหมี่เกี๊ยวหมูแดง", "Egg noodles with wonton and red pork",
      "Thai egg noodles with wontons and red barbecue pork", "1 ชาม", 350, 400, 20, 50, 13),
    F("yum_woonsen", "ยำวุ้นเส้น", "Spicy glass noodle salad",
      "Thai spicy glass noodle salad with shrimp and minced pork (yum woon sen)", "1 จาน", 250, 230, 15, 30, 6),
    F("kung_ob_woonsen", "กุ้งอบวุ้นเส้น", "Baked shrimp with glass noodles",
      "Thai baked prawns with glass noodles in a clay pot", "1 หม้อ", 250, 350, 20, 40, 12),
    # แกง / ต้ม
    F("tom_yum", "ต้มยำกุ้ง", "Tom yum goong",
      "tom yum goong, Thai hot and sour soup with shrimp", "1 ชาม", 350, 180, 18, 8, 8),
    F("tom_kha", "ต้มข่าไก่", "Tom kha gai",
      "tom kha gai, Thai creamy coconut milk soup with chicken and galangal", "1 ชาม", 300, 300, 18, 8, 22),
    F("green_curry", "แกงเขียวหวานไก่", "Green curry with chicken",
      "Thai green curry with chicken and Thai eggplant", "1 ถ้วย", 250, 330, 18, 10, 24),
    F("massaman", "แกงมัสมั่นไก่", "Massaman curry with chicken",
      "Thai massaman curry with chicken and potatoes", "1 ถ้วย", 280, 450, 22, 25, 29),
    F("panang", "พะแนงไก่", "Panang curry with chicken",
      "Thai panang curry, thick red curry with chicken", "1 ถ้วย", 220, 380, 22, 12, 27),
    # ยำ / ตำ / ลาบ / กับข้าว
    F("som_tam", "ส้มตำไทย", "Green papaya salad",
      "Thai green papaya salad (som tam) with tomatoes and peanuts", "1 จาน", 200, 120, 4, 22, 2),
    F("larb", "ลาบหมู", "Spicy minced pork salad",
      "Thai larb, spicy minced pork salad with herbs and toasted rice powder", "1 จาน", 200, 280, 25, 8, 16),
    F("pak_boong", "ผัดผักบุ้งไฟแดง", "Stir-fried morning glory",
      "Thai stir-fried morning glory water spinach", "1 จาน", 150, 150, 4, 8, 11),
    F("priew_wan", "ผัดเปรี้ยวหวาน", "Sweet and sour stir-fry",
      "Thai sweet and sour stir-fry with pork, pineapple, cucumber and tomato", "1 จาน", 250, 280, 15, 25, 13),
    F("khai_jiao", "ไข่เจียว", "Thai omelette",
      "a deep-fried fluffy Thai omelette on its own", "1 ฟอง", 90, 220, 12, 1, 19),
    F("khai_dao", "ไข่ดาว", "Fried egg",
      "a single crispy fried egg sunny side up", "1 ฟอง", 55, 120, 6, 1, 10),
    F("hor_mok", "ห่อหมก", "Steamed fish curry",
      "Thai hor mok, steamed fish curry custard in a banana leaf cup", "1 กระทง", 150, 200, 15, 5, 13),
    F("hoy_tod", "หอยทอด", "Crispy oyster omelette",
      "Thai crispy fried oyster or mussel omelette with bean sprouts (hoy tod)", "1 จาน", 200, 500, 15, 40, 31),
    # ปิ้งย่าง / ทอด / ของว่าง
    F("moo_ping", "หมูปิ้ง", "Grilled pork skewers",
      "Thai grilled marinated pork skewers (moo ping)", "3 ไม้", 120, 300, 21, 12, 19),
    F("satay", "หมูสะเต๊ะ", "Pork satay",
      "pork satay skewers with peanut sauce and cucumber relish", "10 ไม้", 180, 420, 25, 20, 27),
    F("gai_yang", "ไก่ย่าง", "Grilled chicken",
      "Thai grilled chicken (gai yang)", "1 ชิ้น", 150, 300, 28, 3, 19),
    F("gai_tod", "ไก่ทอด", "Fried chicken",
      "crispy deep-fried chicken pieces", "2 ชิ้น", 200, 450, 35, 15, 28),
    F("tod_mun", "ทอดมันปลา", "Thai fish cakes",
      "Thai fried fish cakes (tod mun) with cucumber dipping sauce", "5 ชิ้น", 150, 300, 15, 18, 19),
    F("popia", "ปอเปี๊ยะทอด", "Fried spring rolls",
      "crispy fried spring rolls", "4 ชิ้น", 120, 300, 6, 30, 17),
    # ของหวาน
    F("mango_sticky_rice", "ข้าวเหนียวมะม่วง", "Mango sticky rice",
      "Thai mango sticky rice with coconut cream", "1 จาน", 250, 480, 7, 85, 13),
    F("khanom_krok", "ขนมครก", "Coconut rice pancakes",
      "Thai khanom krok, small round coconut rice pancakes", "10 ชิ้น", 150, 300, 4, 35, 16),
    F("fruit", "ผลไม้รวม", "Mixed fruit",
      "a plate of sliced fresh fruit", "1 จาน", 200, 120, 1, 30, 0),
    # อาหารสากลที่พบบ่อย
    F("burger", "แฮมเบอร์เกอร์", "Hamburger",
      "a hamburger", "1 ชิ้น", 220, 500, 25, 40, 26),
    F("pizza", "พิซซ่า", "Pizza",
      "slices of pizza", "2 ชิ้น", 200, 570, 24, 66, 23),
    F("spaghetti", "สปาเก็ตตี้", "Spaghetti",
      "a plate of spaghetti with tomato sauce", "1 จาน", 350, 550, 20, 75, 18),
    F("sushi", "ซูชิ", "Sushi",
      "a plate of sushi", "8 ชิ้น", 240, 350, 14, 60, 6),
    F("salad", "สลัดผัก", "Green salad",
      "a bowl of fresh green vegetable salad with dressing", "1 จาน", 200, 150, 4, 12, 10),
    F("sandwich", "แซนด์วิช", "Sandwich",
      "a sandwich", "1 ชิ้น", 150, 350, 15, 40, 14),
    # เครื่องดื่ม
    F("thai_tea", "ชาไทยเย็น", "Thai iced tea",
      "a glass of orange Thai iced milk tea", "1 แก้ว", 300, 250, 3, 40, 9),
    F("iced_coffee", "กาแฟเย็น", "Iced coffee",
      "a glass of iced milk coffee", "1 แก้ว", 300, 200, 3, 30, 8),
    F("water", "น้ำเปล่า", "Water",
      "a glass or bottle of plain drinking water", "1 แก้ว", 250, 0, 0, 0, 0),
)
del F

# Things that are not food: the photo is rejected when one of these wins.
NON_FOOD_PROMPTS: tuple[str, ...] = (
    "a photo of a person",
    "a selfie of a face",
    "a photo of a cat or a dog",
    "a cartoon illustration or an icon",
    "a screenshot of text or a document",
    "a photo of a room or a building",
    "a photo of a street, a car or a landscape",
    "a photo of an everyday object such as a phone, a bag or a keyboard",
    "an empty plate or an empty bowl",
    "a blank or blurry image",
)
