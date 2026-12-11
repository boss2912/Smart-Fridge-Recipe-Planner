"""ข้อมูลสมมติของรอบ 4 (#49) — ยังไม่ต่อ database

ส่วนที่ 1 เก็บข้อมูลเป็น list ของ dict ชื่อตารางและคอลัมน์ตรงกับ design/relational-schema.md
ส่วนที่ 2 เป็นฟังก์ชันที่ app.py เรียก แต่ละฟังก์ชันคืนข้อมูลตามรูปที่ backend/ROUTES.md กำหนด

รอบ 5 เปลี่ยนแค่ข้างในฟังก์ชันส่วนที่ 2 เป็น query จริง app.py ไม่ต้องแก้
วันที่ทุกตัวนับจากวันนี้ (TODAY + n วัน) กรณีหมดอายุ/ใกล้หมดอายุจึงยังจริงทุกวันที่เปิดดู
"""

from datetime import date, datetime, timedelta

TODAY = date.today()


def days(n):
    """วันนี้ + n วัน (n ติดลบ = ย้อนหลัง)"""
    return TODAY + timedelta(days=n)


# ---------------------------------------------------------------------------
# ส่วนที่ 1: ข้อมูลในแต่ละตาราง
# ---------------------------------------------------------------------------

# บ้าน 1 กับ 2 ใช้งานอยู่ · บ้าน 3 ถูกปิดบัญชี (ล็อกอินไม่ได้)
household = [
    {"household_id": 1, "login_name": "somchai", "owner_name": "สมชาย", "account_status": "ใช้งาน"},
    {"household_id": 2, "login_name": "somsri", "owner_name": "สมศรี", "account_status": "ใช้งาน"},
    {"household_id": 3, "login_name": "closed", "owner_name": "บ้านที่ปิดแล้ว", "account_status": "ปิด"},
]

admin_account = [
    {"admin_id": 1, "username": "admin"},
]

category = [
    {"category_id": 1, "category_name": "เนื้อ"},
    {"category_id": 2, "category_name": "ผัก"},
    {"category_id": 3, "category_name": "เครื่องปรุง"},
    {"category_id": 4, "category_name": "ไข่"},
    {"category_id": 5, "category_name": "เครื่องดื่ม"},
    {"category_id": 6, "category_name": "อื่นๆ"},
]

ingredient = [
    {"ingredient_id": 1, "household_id": 1, "category_id": 4, "ingredient_name": "ไข่ไก่", "standard_unit": "ฟอง"},
    {"ingredient_id": 2, "household_id": 1, "category_id": 1, "ingredient_name": "หมูสับ", "standard_unit": "กรัม"},
    {"ingredient_id": 3, "household_id": 1, "category_id": 2, "ingredient_name": "ผักบุ้ง", "standard_unit": "กรัม"},
    {"ingredient_id": 4, "household_id": 1, "category_id": 3, "ingredient_name": "น้ำปลา", "standard_unit": "มล."},
    {"ingredient_id": 5, "household_id": 1, "category_id": 5, "ingredient_name": "นมจืด", "standard_unit": "มล."},
    # บ้าน 2 มีไข่ไก่ชื่อเดียวกับบ้าน 1 ได้ เพราะชื่อห้ามซ้ำแค่ในบ้านเดียวกัน
    {"ingredient_id": 6, "household_id": 2, "category_id": 4, "ingredient_name": "ไข่ไก่", "standard_unit": "ฟอง"},
    {"ingredient_id": 7, "household_id": 2, "category_id": 3, "ingredient_name": "ซีอิ๊วขาว", "standard_unit": "มล."},
]

lot = [
    # บ้าน 1
    {"lot_id": 1, "ingredient_id": 1, "purchase_date": days(-3), "expiry_date": days(2), "initial_quantity": 10, "remaining_quantity": 8},   # ใกล้หมดอายุ
    {"lot_id": 2, "ingredient_id": 2, "purchase_date": days(-5), "expiry_date": days(-1), "initial_quantity": 300, "remaining_quantity": 200},  # หมดอายุแล้ว
    {"lot_id": 3, "ingredient_id": 2, "purchase_date": days(-1), "expiry_date": days(5), "initial_quantity": 500, "remaining_quantity": 500},
    {"lot_id": 4, "ingredient_id": 3, "purchase_date": days(-2), "expiry_date": days(1), "initial_quantity": 400, "remaining_quantity": 0},    # ใช้หมดแล้ว
    {"lot_id": 5, "ingredient_id": 4, "purchase_date": days(-30), "expiry_date": None, "initial_quantity": 700, "remaining_quantity": 5},      # ไม่มีวันหมดอายุ
    {"lot_id": 6, "ingredient_id": 5, "purchase_date": days(-1), "expiry_date": days(0), "initial_quantity": 1000, "remaining_quantity": 1000},  # หมดอายุวันนี้ = หมดอายุแล้ว (ADR-023)
    # บ้าน 2
    {"lot_id": 7, "ingredient_id": 6, "purchase_date": days(-1), "expiry_date": days(3), "initial_quantity": 6, "remaining_quantity": 6},
    {"lot_id": 8, "ingredient_id": 7, "purchase_date": days(-10), "expiry_date": None, "initial_quantity": 300, "remaining_quantity": 300},
]

recipe = [
    {"recipe_id": 1, "household_id": 1, "recipe_name": "ไข่เจียวหมูสับ", "instructions": "ตีไข่กับหมูสับ ใส่น้ำปลา แล้วทอด"},
    {"recipe_id": 2, "household_id": 1, "recipe_name": "ผัดผักบุ้ง", "instructions": "ผัดผักบุ้งไฟแรง ใส่น้ำปลา"},
    {"recipe_id": 3, "household_id": 2, "recipe_name": "ไข่ต้ม", "instructions": "ต้มไข่ 7 นาที"},
]

recipe_ingredient = [
    {"recipe_ingredient_id": 1, "recipe_id": 1, "ingredient_id": 1, "quantity_required": 2},
    {"recipe_ingredient_id": 2, "recipe_id": 1, "ingredient_id": 2, "quantity_required": 100},
    {"recipe_ingredient_id": 3, "recipe_id": 1, "ingredient_id": 4, "quantity_required": 10},
    {"recipe_ingredient_id": 4, "recipe_id": 2, "ingredient_id": 3, "quantity_required": 200},
    {"recipe_ingredient_id": 5, "recipe_id": 2, "ingredient_id": 4, "quantity_required": 15},
    {"recipe_ingredient_id": 6, "recipe_id": 3, "ingredient_id": 6, "quantity_required": 1},
]

cooking = [
    {"cooking_id": 1, "recipe_id": 1, "recipe_multiplier": 1, "cooked_at": datetime.combine(days(-1), datetime.min.time()).replace(hour=18)},
    {"cooking_id": 2, "recipe_id": 2, "recipe_multiplier": 2, "cooked_at": datetime.combine(days(-1), datetime.min.time()).replace(hour=12)},
]

discard = [
    {"discard_id": 1, "lot_id": 2, "discarded_quantity": 100, "discarded_date": days(0)},
]


# ---------------------------------------------------------------------------
# ตัวช่วยหาแถวเดียวจาก id
# ---------------------------------------------------------------------------

def find(rows, key, value):
    """คืนแถวแรกที่ rows[key] == value ถ้าไม่เจอคืน None"""
    for row in rows:
        if row[key] == value:
            return row
    return None


def household_of_lot(lot_id):
    """บ้านของล็อตหาได้จาก lot → ingredient → household (ล็อตไม่มี household_id ตามผล #40)"""
    the_lot = find(lot, "lot_id", lot_id)
    if the_lot is None:
        return None
    return find(ingredient, "ingredient_id", the_lot["ingredient_id"])["household_id"]


def household_of_recipe(recipe_id):
    the_recipe = find(recipe, "recipe_id", recipe_id)
    return None if the_recipe is None else the_recipe["household_id"]


def household_of_ingredient(ingredient_id):
    the_ingredient = find(ingredient, "ingredient_id", ingredient_id)
    return None if the_ingredient is None else the_ingredient["household_id"]


def household_of_cooking(cooking_id):
    """บ้านของการทำอาหารหาได้จาก cooking → recipe → household"""
    the_cooking = find(cooking, "cooking_id", cooking_id)
    return None if the_cooking is None else household_of_recipe(the_cooking["recipe_id"])


def household_of_discard(discard_id):
    the_discard = find(discard, "discard_id", discard_id)
    return None if the_discard is None else household_of_lot(the_discard["lot_id"])


# ---------------------------------------------------------------------------
# ส่วนที่ 2: ข้อมูลที่แต่ละหน้าใช้ (รูปตาม backend/ROUTES.md)
# ---------------------------------------------------------------------------

def lot_row(the_lot):
    """แปลงล็อต 1 แถวเป็นแถวที่หน้า /fridge ใช้ (เติมชื่อ หมวด หน่วย จากตารางอื่น)"""
    the_ingredient = find(ingredient, "ingredient_id", the_lot["ingredient_id"])
    the_category = find(category, "category_id", the_ingredient["category_id"])
    return {
        "lot_id": the_lot["lot_id"],
        "ingredient_name": the_ingredient["ingredient_name"],
        "category_name": the_category["category_name"],
        "standard_unit": the_ingredient["standard_unit"],
        "purchase_date": the_lot["purchase_date"],
        "expiry_date": the_lot["expiry_date"],
        "remaining_quantity": the_lot["remaining_quantity"],
    }


def fridge_lots(household_id):
    """/fridge: ล็อตของบ้านนี้ที่ยังเหลือของ (remaining_quantity > 0)"""
    rows = []
    for the_lot in lot:
        if household_of_lot(the_lot["lot_id"]) == household_id and the_lot["remaining_quantity"] > 0:
            rows.append(lot_row(the_lot))
    return rows


def alert_lots(household_id):
    """/alerts: คืน 2 list คือ ใกล้หมดอายุ (เหลือ 1–3 วัน) กับ หมดอายุแล้ว (expiry_date <= วันนี้)"""
    near_expiry = []
    expired = []
    for row in fridge_lots(household_id):
        if row["expiry_date"] is None:
            continue  # ไม่มีวันหมดอายุ ไม่เตือน
        days_left = (row["expiry_date"] - TODAY).days
        if days_left <= 0:
            expired.append(row)
        elif days_left <= 3:
            near_expiry.append({**row, "days_left": days_left})
    return near_expiry, expired


def ingredients_of(household_id):
    """/ingredients และฟอร์มเพิ่มของ/สูตร: วัตถุดิบของบ้านนี้
    unit_locked = True เมื่อวัตถุดิบมีล็อตแล้วหรืออยู่ในสูตรแล้ว (ห้ามแก้หน่วย)"""
    rows = []
    for the_ingredient in ingredient:
        if the_ingredient["household_id"] != household_id:
            continue
        ingredient_id = the_ingredient["ingredient_id"]
        has_lot = find(lot, "ingredient_id", ingredient_id) is not None
        in_recipe = find(recipe_ingredient, "ingredient_id", ingredient_id) is not None
        rows.append({
            "ingredient_id": ingredient_id,
            "ingredient_name": the_ingredient["ingredient_name"],
            "category_name": find(category, "category_id", the_ingredient["category_id"])["category_name"],
            "standard_unit": the_ingredient["standard_unit"],
            "unit_locked": has_lot or in_recipe,
        })
    return rows


def recipes_of(household_id):
    """/recipes: รายชื่อสูตรของบ้านนี้"""
    return [
        {"recipe_id": r["recipe_id"], "recipe_name": r["recipe_name"]}
        for r in recipe
        if r["household_id"] == household_id
    ]


def recipe_detail(recipe_id):
    """/recipes/<id>/cook และ /recipes/<id>/edit: สูตร 1 สูตรพร้อมวัตถุดิบในสูตร"""
    the_recipe = find(recipe, "recipe_id", recipe_id)
    items = []
    for ri in recipe_ingredient:
        if ri["recipe_id"] != recipe_id:
            continue
        the_ingredient = find(ingredient, "ingredient_id", ri["ingredient_id"])
        items.append({
            "ingredient_id": ri["ingredient_id"],
            "ingredient_name": the_ingredient["ingredient_name"],
            "quantity_required": ri["quantity_required"],
            "standard_unit": the_ingredient["standard_unit"],
            "is_seasoning": the_ingredient["category_id"] == 3,  # หมวด 3 = เครื่องปรุง
        })
    return {
        "recipe_id": the_recipe["recipe_id"],
        "recipe_name": the_recipe["recipe_name"],
        "instructions": the_recipe["instructions"],
        "items": items,
    }


def seasonings_of(household_id):
    """/recipes/<id>/cook: เครื่องปรุงของบ้านสำหรับใส่เพิ่ม"""
    return [
        {"ingredient_id": i["ingredient_id"], "ingredient_name": i["ingredient_name"], "standard_unit": i["standard_unit"]}
        for i in ingredient
        if i["household_id"] == household_id and i["category_id"] == 3
    ]


# /menus: ค่าตายตัว — การคำนวณว่าเมนูไหนทำได้เป็นงาน "SQL query ตามกฎของระบบ" (รอบ 5–6)
MENUS = {
    1: [{"recipe_id": 1, "recipe_name": "ไข่เจียวหมูสับ", "seasoning_short": True}],
    2: [{"recipe_id": 3, "recipe_name": "ไข่ต้ม", "seasoning_short": False}],
}


def menus_of(household_id):
    return MENUS.get(household_id, [])


def history_of(household_id):
    """/history: คืน cookings, discards, summary ของบ้านนี้"""
    cookings = []
    for c in cooking:
        if household_of_cooking(c["cooking_id"]) == household_id:
            cookings.append({
                "cooking_id": c["cooking_id"],
                "cooked_at": c["cooked_at"],
                "recipe_name": find(recipe, "recipe_id", c["recipe_id"])["recipe_name"],
                "recipe_multiplier": c["recipe_multiplier"],
            })
    discards = []
    for d in discard:
        if household_of_discard(d["discard_id"]) == household_id:
            row = lot_row(find(lot, "lot_id", d["lot_id"]))
            discards.append({
                "discard_id": d["discard_id"],
                "discarded_date": d["discarded_date"],
                "ingredient_name": row["ingredient_name"],
                "discarded_quantity": d["discarded_quantity"],
                "standard_unit": row["standard_unit"],
            })
    # ยอดสรุปเป็นค่าตายตัว — งานของทีม SQL query (รอบ 6)
    summary = {"total_discarded": 1, "top_recipes": [{"recipe_name": "ไข่เจียวหมูสับ", "times": 1}]}
    return cookings, discards, summary


def households_by_status(status):
    """/admin/households: บ้านตามสถานะ ('ใช้งาน' หรือ 'ปิด')"""
    return [
        {"household_id": h["household_id"], "login_name": h["login_name"], "owner_name": h["owner_name"]}
        for h in household
        if h["account_status"] == status
    ]


# /admin/dashboard: ค่าตายตัว — งานของทีม SQL query (รอบ 6)
DASHBOARD = {
    "lots_by_weekday": [{"weekday": "จันทร์", "count": 3}, {"weekday": "เสาร์", "count": 5}],
    "cookings_per_week": [{"week": "สัปดาห์นี้", "count": 2}],
    "discard_by_household": [{"login_name": "somchai", "total": 1}],
    "top_recipes": [{"recipe_name": "ไข่เจียวหมูสับ", "times": 1}],
}
