# ข้อตกลงหน้าเว็บและ route — frontend ↔ backend

ข้อตกลงของ [#37](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/37) ใช้ตอนทำหน้าเว็บข้อมูลสมมติในรอบ 4 และต่อ database จริงในรอบ 5 ([ROADMAP](../docs/ROADMAP.md))

- ทุกหน้าเป็น template HTML ที่ Flask ส่ง ฟอร์มส่งแบบ `POST` แล้ว redirect กลับ (ไม่มี JSON API · JavaScript เฉพาะที่จำเป็น [ADR-009](../docs/DECISIONS.md#adr-009--เลือกภาษาและวิธีรันเว็บแอป))
- ชื่อตัวแปรและชื่อฟิลด์ฟอร์มใช้ชื่อคอลัมน์ใน ER (`design/er-diagram.drawio`) ตามผล [#40](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/40): ใช้ `recipe_multiplier` · `lot` กับ `cooking` ไม่มี `household_id`
- กฎของแต่ละหน้ามาจาก [`../design/business-rules.md`](../design/business-rules.md) (เลขข้อในวงเล็บ)
- ฟิลด์ที่ส่งได้หลายแถวในฟอร์มเดียว (มี `[]` ท้ายชื่อ) ตั้งชื่อ input ซ้ำกันทุกแถว backend อ่านด้วย `request.form.getlist("ชื่อ")`

## สิทธิ์

| ป้าย | ใครเปิดได้ | backend ต้องตรวจ |
|---|---|---|
| ทุกคน | ไม่ต้องล็อกอิน | — |
| บ้าน | บ้านที่ล็อกอินแล้ว | `session["household_id"]` มีค่า · บ้านยังมีสถานะใช้งาน (เช็คทุกคำขอ บ้านที่ถูกปิดระหว่างใช้งานจะถูกออกจากระบบ) · ทุก query กรองด้วย `household_id` จาก session เท่านั้น ห้ามรับจากฟอร์ม · ถ้า id ใน URL (`lot_id` `recipe_id` ฯลฯ) ไม่ใช่ของบ้านนี้ ตอบ 404 |
| ผู้ดูแล | ผู้ดูแลระบบที่ล็อกอินแล้ว | `session["admin_id"]` มีค่า · ผู้ดูแลเปิดหน้าของบ้านไม่ได้ และบ้านเปิดหน้า `/admin/...` ไม่ได้ (ตอบ 403) |

## รายการหน้า

### ทุกคน

| URL | method | Flask ส่งเข้า template | ฟอร์มส่งกลับ | หมายเหตุ |
|---|---|---|---|---|
| `/` | GET | — | — | หน้าแรก ลิงก์ไปล็อกอินและสมัคร (มีอยู่แล้วใน `app.py`) |
| `/login` | GET · POST | `error` | `login_name` · `password` | สำเร็จ → `/fridge` · บ้านที่ถูกปิดล็อกอินไม่ได้ (2.2) |
| `/register` | GET · POST | `error` | `login_name` · `password` · `owner_name` | สร้างบ้าน + คัดลอกชุดวัตถุดิบและสูตรเริ่มต้นในธุรกรรมเดียว ([ADR-022](../docs/DECISIONS.md#adr-022--คัดลอกชุดวัตถุดิบและสูตรเริ่มต้นให้บ้านใหม่ตอนสมัคร)) · `login_name` ห้ามซ้ำแม้บ้านที่ถูกปิด (2.1) |
| `/logout` | POST | — | — | ล้าง session → `/` |
| `/admin/login` | GET · POST | `error` | `username` · `password` | สำเร็จ → `/admin/households` |

### บ้าน — ตู้เย็นและของเข้าตู้

| URL | method | Flask ส่งเข้า template | ฟอร์มส่งกลับ | หมายเหตุ |
|---|---|---|---|---|
| `/fridge` | GET | `lots`: แต่ละแถวมี `lot_id` · `ingredient_name` · `category_name` · `standard_unit` · `purchase_date` · `expiry_date` · `remaining_quantity` | — | แสดงเฉพาะล็อตที่ `remaining_quantity > 0` (2.4) |
| `/alerts` | GET | `near_expiry`: `lot_id` · `ingredient_name` · `remaining_quantity` · `standard_unit` · `expiry_date` · `days_left` · `expired`: ช่องเดียวกันแต่ไม่มี `days_left` | — | ใกล้หมดอายุ = เหลือ 1–3 วัน · หมดอายุแล้ว = `expiry_date <= วันนี้` · ล็อตไม่มีวันหมดอายุไม่ขึ้น (2.4) |
| `/fridge/add` | GET · POST | `ingredients`: `ingredient_id` · `ingredient_name` · `standard_unit` · `category_name` · `today` | `purchase_date` (1 ค่าต่อตะกร้า ค่าเริ่มต้นวันนี้) · `ingredient_id[]` · `initial_quantity[]` · `expiry_date[]` (เว้นว่างได้) | หน้าแบบตะกร้า 1 แถวต่อวัตถุดิบ · วันซื้อและวันหมดอายุตรงกับล็อตเดิม → บวกเข้าล็อตเดิม (2.4) |
| `/lots/<lot_id>/edit` | POST | — | `initial_quantity` | แก้ได้เฉพาะล็อตที่ยังไม่มีบันทึกหักหรือทิ้ง ตั้งจำนวนเริ่มต้นและคงเหลือเท่ากัน (2.9) |
| `/lots/<lot_id>/delete` | POST | — | — | ลบได้เฉพาะล็อตที่ยังไม่มีบันทึกหักหรือทิ้ง (2.9) |
| `/lots/<lot_id>/discard` | GET · POST | `lot`: `lot_id` · `ingredient_name` · `remaining_quantity` · `standard_unit` · `today` | `discarded_quantity` · `discarded_date` (ค่าเริ่มต้นวันนี้) | ทิ้งเกินที่เหลือไม่ได้ · หักกับบันทึกอยู่ในธุรกรรมเดียว (2.8) |

### บ้าน — เมนูและทำอาหาร

| URL | method | Flask ส่งเข้า template | ฟอร์มส่งกลับ | หมายเหตุ |
|---|---|---|---|---|
| `/menus` | GET | `menus`: `recipe_id` · `recipe_name` · `seasoning_short` (true = ขึ้นป้าย "เครื่องปรุงไม่พอ") | — | เมนูที่ทำได้ 1 เท่า จากของที่ยังไม่หมดอายุ (2.6) |
| `/recipes/<recipe_id>/cook` | GET · POST | `recipe`: `recipe_id` · `recipe_name` · `instructions` · `items`: `ingredient_name` · `quantity_required` · `standard_unit` · `is_seasoning` · `seasonings`: `ingredient_id` · `ingredient_name` · `standard_unit` (เครื่องปรุงของบ้านสำหรับใส่เพิ่ม) | `recipe_multiplier` (จำนวนเต็ม ≥ 1) · `extra_ingredient_id[]` · `extra_quantity[]` · หรือ `no_extra` | ของที่ไม่ใช่เครื่องปรุงไม่พอ → ไม่บันทึกอะไรเลย แสดง `error` · เครื่องปรุงหักเท่าที่มี · ทุกอย่างอยู่ในธุรกรรมเดียว (2.7) |

### บ้าน — วัตถุดิบและสูตร

| URL | method | Flask ส่งเข้า template | ฟอร์มส่งกลับ | หมายเหตุ |
|---|---|---|---|---|
| `/ingredients` | GET · POST | `ingredients`: `ingredient_id` · `ingredient_name` · `category_name` · `standard_unit` · `unit_locked` · `categories`: `category_id` · `category_name` | `ingredient_name` · `category_id` · `standard_unit` | POST = เพิ่มวัตถุดิบ · ชื่อห้ามซ้ำในบ้าน (2.3) |
| `/ingredients/<ingredient_id>/edit` | POST | — | `ingredient_name` · `category_id` · `standard_unit` | `unit_locked` = true (มีล็อตหรืออยู่ในสูตรแล้ว) → ห้ามแก้ `standard_unit` (2.3 · 2.9) |
| `/recipes` | GET | `recipes`: `recipe_id` · `recipe_name` | — | |
| `/recipes/new` | GET · POST | `ingredients` (เหมือนหน้า `/ingredients`) | `recipe_name` · `instructions` · `ingredient_id[]` · `quantity_required[]` | ปริมาณคือของ 1 เท่า · วัตถุดิบซ้ำในสูตรเดียวไม่ได้ (2.5) |
| `/recipes/<recipe_id>/edit` | GET · POST | `recipe` + `items`: `ingredient_id` · `quantity_required` · `ingredients` | ช่องเดียวกับ `/recipes/new` | |

### บ้าน — ประวัติ

| URL | method | Flask ส่งเข้า template | ฟอร์มส่งกลับ | หมายเหตุ |
|---|---|---|---|---|
| `/history` | GET | `cookings`: `cooking_id` · `cooked_at` · `recipe_name` · `recipe_multiplier` · `discards`: `discard_id` · `discarded_date` · `ingredient_name` · `discarded_quantity` · `standard_unit` · `summary`: `total_discarded` · `top_recipes` (`recipe_name` · `times`) | — | ยอดทิ้ง · เมนูที่ทำบ่อย (2.10) |
| `/cookings/<cooking_id>/cancel` | POST | — | — | ลบแถวแล้วคืนของเข้าล็อตเดิมในธุรกรรมเดียว (2.9 · [ADR-019](../docs/DECISIONS.md#adr-019--ยกเลิกการทำอาหารหรือการทิ้ง--ลบแถว)) |
| `/discards/<discard_id>/cancel` | POST | — | — | เหมือนบรรทัดบน |

### ผู้ดูแลระบบ

| URL | method | Flask ส่งเข้า template | ฟอร์มส่งกลับ | หมายเหตุ |
|---|---|---|---|---|
| `/admin/households` | GET | `households`: `household_id` · `login_name` · `owner_name` (บ้านที่ใช้งาน) · `closed_households`: ช่องเดียวกัน (บ้านที่ถูกปิด แยกไว้อีกส่วนเพื่อกดเปิดคืน) | — | รายชื่อหลักไม่แสดงบ้านที่ถูกปิด (2.2) |
| `/admin/households/<household_id>` | GET | `household` + `lots` (ช่องเดียวกับ `/fridge`) | — | ดูอย่างเดียว ไม่มีปุ่มแก้หรือทิ้ง (2.2) |
| `/admin/households/<household_id>/close` | POST | — | — | ตั้ง `account_status` เป็น ปิด (2.2) |
| `/admin/households/<household_id>/reopen` | POST | — | — | ตั้ง `account_status` เป็น ใช้งาน (2.2) |
| `/admin/dashboard` | GET | `lots_by_weekday` (`weekday` · `count`) · `cookings_per_week` (`week` · `count`) · `discard_by_household` (`login_name` · `total`) · `top_recipes` (`recipe_name` · `times`) | — | ภาพรวมทุกบ้าน (2.10) |

## ชื่อไฟล์ template

ไฟล์อยู่ใน [`../frontend/templates/`](../frontend/templates/) · route แบบ `POST` อย่างเดียวไม่มี template (ส่งแล้ว redirect) · ไฟล์ที่ frontend ยังไม่ทำเป็นหน้าเปล่าที่ extend `base.html` ([#49](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/49)) ทำหน้าจริงแล้วเขียนทับไฟล์เดิมได้เลย

| URL | template |
|---|---|
| `/` | `index.html` |
| `/login` | `login.html` |
| `/register` | `register.html` |
| `/admin/login` | `admin_login.html` |
| `/fridge` | `fridge.html` |
| `/alerts` | `alerts.html` |
| `/fridge/add` | `fridge_add.html` |
| `/lots/<lot_id>/discard` | `lot_discard.html` |
| `/menus` | `menus.html` |
| `/recipes/<recipe_id>/cook` | `recipe_cook.html` |
| `/ingredients` | `ingredients.html` |
| `/recipes` | `recipes.html` |
| `/recipes/new` · `/recipes/<recipe_id>/edit` | `recipe_form.html` (ไฟล์เดียวกัน · หน้าสร้างใหม่ได้ `recipe` เป็น `None` และ `items` ว่าง) |
| `/history` | `history.html` |
| `/admin/households` | `admin_households.html` |
| `/admin/households/<household_id>` | `admin_household.html` |
| `/admin/dashboard` | `admin_dashboard.html` |

## จุดที่เลือกค่าเริ่มต้นไว้

กฎยังไม่ได้ระบุ 4 จุดนี้ จึงเลือกค่าที่ทำง่ายที่สุดไว้ก่อน ถ้าจะเปลี่ยนให้เปิด issue แล้วแก้ไฟล์นี้

1. วันซื้อในตะกร้าใส่ 1 ค่าต่อตะกร้า ไม่ใช่ต่อแถว
2. วันที่ทิ้งให้ผู้ใช้แก้ได้ ค่าเริ่มต้นเป็นวันนี้
3. บ้านที่ถูกปิดแสดงแยกอีกส่วนในหน้า `/admin/households` เพื่อให้ผู้ดูแลกดเปิดคืนได้
4. backend เช็คสถานะบ้านทุกคำขอ ไม่ใช่แค่ตอนล็อกอิน
