from app.food_catalog import FOODS, NON_FOOD_PROMPTS


def test_keys_and_names_unique():
    assert len({f.key for f in FOODS}) == len(FOODS)
    assert len({f.name_th for f in FOODS}) == len(FOODS)
    assert len(FOODS) >= 40 and len(NON_FOOD_PROMPTS) >= 8


def test_every_item_is_complete():
    for f in FOODS:
        assert f.name_th and f.name_en and f.prompt and f.portion_description_th, f.key
        assert f.portion_grams > 0, f.key
        assert min(f.calories_kcal, f.protein_g, f.carbs_g, f.fat_g) >= 0, f.key


def test_macros_agree_with_calories():
    for f in FOODS:
        if f.calories_kcal == 0:
            continue
        from_macros = 4 * f.protein_g + 4 * f.carbs_g + 9 * f.fat_g
        assert abs(from_macros - f.calories_kcal) / f.calories_kcal < 0.15, f.key


def test_mockup_dishes_present():
    names = {f.name_th for f in FOODS}
    assert {"ข้าวกะเพราไก่ไข่ดาว", "ส้มตำไทย", "ข้าวมันไก่", "น้ำเปล่า"} <= names
