# Relational Schema + Normalization — Smart Fridge & Recipe Planner

แปลงจาก [ER Diagram](er-diagram.drawio.png) (10 entities · 10 เส้นความสัมพันธ์ หลังแก้ตามผล [#40](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/40) ใน #45) ตาม[กฎของระบบ](business-rules.md) ข้อ 3 · DBMS คือ PostgreSQL 18 ([ADR-005](../docs/DECISIONS.md#adr-005--เลือก-dbms))

ไฟล์นี้กำหนดชื่อตาราง คอลัมน์ ชนิดข้อมูล และ constraint ให้ทุกคนใช้ตรงกัน (จุดที่ต้องคุยกันก่อนลงมือ ข้อ 1 · 2 ใน [`../docs/TEAM_AND_WORKFLOW.md`](../docs/TEAM_AND_WORKFLOW.md#จุดที่ต้องคุยกันก่อนลงมือ)) · คำสั่ง `CREATE TABLE` จริงแต่ละคนเขียนเองในขั้น 3 ตาม [ADR-018](../docs/DECISIONS.md#adr-018--ทุกคนเขียน-sql-ตารางของตัวเองคนละ-1-เรื่อง)

## 1. Schema โดยย่อ

```text
household       ( household_id, login_name, password_hash, owner_name, account_status )
admin_account   ( admin_id, username, password_hash )
category        ( category_id, category_name )
ingredient      ( ingredient_id, category_id → category, household_id → household, ingredient_name, standard_unit )
lot             ( lot_id, ingredient_id → ingredient, purchase_date, expiry_date, initial_quantity, remaining_quantity )
recipe          ( recipe_id, household_id → household, recipe_name, instructions )
recipe_ingredient ( recipe_ingredient_id, recipe_id → recipe, ingredient_id → ingredient, quantity_required )
cooking         ( cooking_id, recipe_id → recipe, recipe_multiplier, cooked_at )
lot_deduction   ( deduction_id, cooking_id → cooking, lot_id → lot, deducted_quantity )
discard         ( discard_id, lot_id → lot, discarded_quantity, discarded_date )
```

PK ทุกตัวคือคอลัมน์แรกของแต่ละตาราง · `→` คือ FK อ้างไปที่ PK ของตารางนั้น

## 2. ชนิดข้อมูลที่ใช้ร่วมกัน

| ใช้กับ | ชนิด PostgreSQL | เหตุผล |
|---|---|---|
| PK ทุกตาราง | `integer GENERATED ALWAYS AS IDENTITY` | ฐานข้อมูลออกเลขให้เอง แบบมาตรฐาน SQL (แทน `serial` แบบเก่า) |
| FK ทุกตัว | `integer` | ชนิดเดียวกับ PK ที่อ้างถึง |
| ข้อความ | `text` | PostgreSQL เก็บ `text` กับ `varchar` แบบเดียวกัน ความยาวบังคับด้วย backend ถ้าต้องการ |
| จำนวนของ (ล็อต · ในสูตร · หัก · ทิ้ง) | `numeric(10,2)` | หน่วยมาตรฐานมีทั้งนับชิ้นและชั่งตวง (ฟอง · กรัม · มล.) และเครื่องปรุงใส่แบบประมาณได้ (ข้อ 2.7) จึงต้องมีทศนิยม · `numeric` เก็บทศนิยมตรงตามค่า ไม่คลาดแบบ `real` (เช่น 0.1 + 0.2 ได้ 0.3 พอดี) · ค่าที่ละเอียดเกิน 2 ตำแหน่งถูกปัดเหลือ 2 ตำแหน่ง (0.333 → 0.33) |
| จำนวนเท่าของการทำอาหาร | `integer` | จำนวนเต็มตั้งแต่ 1 ([ADR-017](../docs/DECISIONS.md#adr-017--ทำอาหารเลือกได้ว่าทำกี่เท่าของสูตร)) |
| วันซื้อ · วันหมดอายุ · วันที่ทิ้ง | `date` | ใช้แค่วัน เทียบกับ `CURRENT_DATE` ([ADR-023](../docs/DECISIONS.md#adr-023--วันหมดอายุตรงกับวันนี้--หมดอายุแล้ว-และตั้ง-timezone-เวลาไทย)) |
| วันเวลาที่ทำอาหาร | `timestamptz` | ต้องรู้เวลาด้วย (dashboard นับต่อสัปดาห์ ข้อ 2.10) · แสดงเป็นเวลาไทยตาม timezone `Asia/Bangkok` (ADR-023) |

"ข้อความต้องไม่ว่าง" ในข้อ 3 เขียนเป็น `CHECK (btrim(คอลัมน์) <> '')` ซึ่งกันได้ทั้งข้อความว่างและช่องว่างล้วน

## 3. รายละเอียดแต่ละตาราง

คอลัมน์ที่ไม่ได้เขียนว่า "ว่างได้" เป็น `NOT NULL` ทุกตัว · FK ทุกตัวใช้ `ON DELETE RESTRICT` (ลบแถวแม่ที่ยังมีแถวลูกอ้างถึงไม่ได้ ตามข้อ 3)

### 3.1 `household` — บัญชีบ้าน (ข้อ 2.1)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `household_id` | integer identity | PK | |
| `login_name` | text | UNIQUE | ไม่ว่าง · ห้ามซ้ำแม้บ้านนั้นถูกปิดบัญชีแล้ว |
| `password_hash` | text | | เก็บค่าที่ hash แล้วเท่านั้น |
| `owner_name` | text | | ไม่ว่าง |
| `account_status` | text | | `CHECK (account_status IN ('ใช้งาน', 'ปิด'))` |

ลบบ้านไม่ได้ ใช้ปิดบัญชีแทน (ข้อ 2.2) · FK จาก `ingredient` และ `recipe` กันการลบไว้แล้ว

### 3.2 `admin_account` — บัญชีผู้ดูแลระบบ (ข้อ 2.2)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `admin_id` | integer identity | PK | |
| `username` | text | UNIQUE | ไม่ว่าง |
| `password_hash` | text | | |

ไม่สังกัดบ้าน จึงไม่มี FK

### 3.3 `category` — หมวดหมู่ (ข้อ 2.3)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `category_id` | integer identity | PK | |
| `category_name` | text | UNIQUE | `CHECK (category_name IN ('เนื้อ', 'ผัก', 'เครื่องปรุง', 'ไข่', 'เครื่องดื่ม', 'อื่นๆ'))` |

ทุกบ้านใช้ชุดเดียวกัน · ระบบแยกเครื่องปรุงด้วย `category_name = 'เครื่องปรุง'` (ข้อ 2.6 · 2.7)

### 3.4 `ingredient` — วัตถุดิบของแต่ละบ้าน (ข้อ 2.3)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `ingredient_id` | integer identity | PK | |
| `category_id` | integer | FK → `category` | |
| `household_id` | integer | FK → `household` | |
| `ingredient_name` | text | | ไม่ว่าง |
| `standard_unit` | text | | ไม่ว่าง · แก้ได้เฉพาะตอนยังไม่มีล็อตและยังไม่อยู่ในสูตร (หัวข้อ 5) |

`UNIQUE (household_id, ingredient_name)` — ชื่อห้ามซ้ำภายในบ้านเดียวกัน

### 3.5 `lot` — ของในตู้แต่ละล็อต (ข้อ 2.4)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `lot_id` | integer identity | PK | |
| `ingredient_id` | integer | FK → `ingredient` | |
| `purchase_date` | date | | |
| `expiry_date` | date | | **ว่างได้** = ไม่หมดอายุ |
| `initial_quantity` | numeric(10,2) | | `> 0` |
| `remaining_quantity` | numeric(10,2) | | `>= 0` และ `<= initial_quantity` |

- `CHECK (expiry_date >= purchase_date)` — ถ้า `expiry_date` ว่าง CHECK ได้ค่า NULL ซึ่ง PostgreSQL นับว่าผ่าน จึงตรงกับ "ถ้ามี" ในข้อ 3
- `UNIQUE NULLS NOT DISTINCT (ingredient_id, purchase_date, expiry_date)` — ดูหัวข้อ 6.3 ว่าทำไมต้องมี `NULLS NOT DISTINCT`
- ไม่มี `household_id` บ้านของล็อตคือ `lot → ingredient → household` (ผล #40 · หัวข้อ 6.4)

### 3.6 `recipe` — สูตรอาหารของแต่ละบ้าน (ข้อ 2.5)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `recipe_id` | integer identity | PK | |
| `household_id` | integer | FK → `household` | |
| `recipe_name` | text | | ไม่ว่าง |
| `instructions` | text | | ไม่ว่าง |

`UNIQUE (household_id, recipe_name)` — ชื่อเมนูห้ามซ้ำภายในบ้านเดียวกัน

### 3.7 `recipe_ingredient` — วัตถุดิบในแต่ละสูตร (associative entity ของ M:N · ข้อ 2.5)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `recipe_ingredient_id` | integer identity | PK | |
| `recipe_id` | integer | FK → `recipe` | |
| `ingredient_id` | integer | FK → `ingredient` | |
| `quantity_required` | numeric(10,2) | | `> 0` · ปริมาณของการทำ 1 เท่า |

`UNIQUE (recipe_id, ingredient_id)` — วัตถุดิบเดียวกันอยู่ในสูตรเดียวกันได้ครั้งเดียว

### 3.8 `cooking` — ประวัติการทำอาหาร (ข้อ 2.7)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `cooking_id` | integer identity | PK | |
| `recipe_id` | integer | FK → `recipe` | |
| `recipe_multiplier` | integer | | `>= 1` |
| `cooked_at` | timestamptz | | |

ไม่มี `household_id` บ้านของการทำอาหารคือ `cooking → recipe → household` (ผล #40)

### 3.9 `lot_deduction` — บันทึกว่าทำอาหารครั้งนั้นหักล็อตไหนไปเท่าไร (ข้อ 2.7 · ADR-012)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `deduction_id` | integer identity | PK | |
| `cooking_id` | integer | FK → `cooking` | |
| `lot_id` | integer | FK → `lot` | |
| `deducted_quantity` | numeric(10,2) | | `> 0` |

`UNIQUE (cooking_id, lot_id)` — ล็อตเดียวกันถูกหักได้ 1 แถวต่อการทำอาหาร 1 ครั้ง (เครื่องปรุงรวมยอดก่อนหัก ข้อ 2.7)

### 3.10 `discard` — ประวัติการทิ้งของ (ข้อ 2.8 · ADR-003)

| คอลัมน์ | ชนิด | Key | กฎ |
|---|---|---|---|
| `discard_id` | integer identity | PK | |
| `lot_id` | integer | FK → `lot` | |
| `discarded_quantity` | numeric(10,2) | | `> 0` |
| `discarded_date` | date | | |

ทิ้งเกินที่ล็อตเหลือไม่ได้: ตอนทิ้งต้อง `UPDATE lot SET remaining_quantity = remaining_quantity - …` ในธุรกรรมเดียวกัน ถ้าเกิน CHECK `remaining_quantity >= 0` ของ `lot` จะไม่ยอม ธุรกรรมทั้งก้อนจึงไม่บันทึก

## 4. FK ครบทุกเส้นใน ER

| # | เส้นใน ER | FK | ฝั่งลูก |
|---|---|---|---|
| 1 | `category` ‖—o< `ingredient` | `ingredient.category_id` → `category` | 0..N |
| 2 | `household` ‖—o< `ingredient` | `ingredient.household_id` → `household` | 0..N |
| 3 | `household` ‖—o< `recipe` | `recipe.household_id` → `household` | 0..N |
| 4 | `ingredient` ‖—o< `lot` | `lot.ingredient_id` → `ingredient` | 0..N |
| 5 | `recipe` ‖—|< `recipe_ingredient` | `recipe_ingredient.recipe_id` → `recipe` | **1..N** |
| 6 | `ingredient` ‖—o< `recipe_ingredient` | `recipe_ingredient.ingredient_id` → `ingredient` | 0..N |
| 7 | `recipe` ‖—o< `cooking` | `cooking.recipe_id` → `recipe` | 0..N |
| 8 | `cooking` ‖—o< `lot_deduction` | `lot_deduction.cooking_id` → `cooking` | 0..N |
| 9 | `lot` ‖—o< `lot_deduction` | `lot_deduction.lot_id` → `lot` | 0..N |
| 10 | `lot` ‖—o< `discard` | `discard.lot_id` → `lot` | 0..N |

ฝั่งแม่ทุกเส้นเป็น "ต้องมี 1" FK ทุกตัวจึง `NOT NULL` (ข้อ 3) · `admin_account` ไม่มีเส้นกับใคร

## 5. กฎที่ PK / FK / UNIQUE / CHECK บังคับเองไม่ได้

ต้องบังคับด้วย trigger ใน PostgreSQL หรือให้ backend เช็คในธุรกรรมเดียว (ข้อ 3) · ทีม SQL query และ backend ใช้รายการนี้

| # | กฎ | ทำไม DDL ธรรมดาบังคับไม่ได้ |
|---|---|---|
| 1 | วัตถุดิบในสูตรต้องเป็นของบ้านเดียวกับสูตร (`recipe_ingredient`) | ตารางลูกไม่มีคอลัมน์บ้าน ต้องเทียบ `recipe.household_id` กับ `ingredient.household_id` ซึ่งอยู่คนละตาราง |
| 2 | การทำอาหารกับล็อตที่ถูกหักต้องเป็นบ้านเดียวกัน (`lot_deduction`) | ต้องเทียบผ่าน 2 ทาง `cooking → recipe → household` กับ `lot → ingredient → household` |
| 3 | ห้ามแก้ `standard_unit` ของวัตถุดิบที่มีล็อตหรืออยู่ในสูตรแล้ว | FK บังคับ `UPDATE` คอลัมน์ที่ไม่ใช่ key ไม่ได้ |
| 4 | สูตรต้องมีวัตถุดิบอย่างน้อย 1 อย่าง (เส้นที่ 5 เป็น 1..N) | FK บอกได้แค่ว่าแถวลูกต้องมีแม่ บอกไม่ได้ว่าแม่ต้องมีลูก · สร้างสูตรกับวัตถุดิบในสูตรในธุรกรรมเดียว |
| 5 | แก้ล็อตได้เฉพาะล็อตที่ยังไม่มีบันทึกหักหรือทิ้ง (ข้อ 2.9) | ต้องดูว่ามีแถวใน `lot_deduction` หรือ `discard` อ้างถึงหรือยัง |
| 6 | `remaining_quantity` ต้องตรงกับ `initial_quantity` − ยอดหัก − ยอดทิ้ง | เป็นค่าที่คำนวณจากตารางอื่นได้ (หัวข้อ 6.5) ทุกการหัก ทิ้ง และยกเลิก ต้องแก้ `remaining_quantity` ในธุรกรรมเดียวกัน (ADR-001 · ADR-003 · ADR-019) |
| 7 | ตัดช่องว่างหัวท้ายของข้อความก่อนบันทึก | backend ทำก่อนส่งเข้าฐานข้อมูล · CHECK กันได้แค่ข้อความว่าง |

## 6. Normalization

### 6.1 Functional Dependencies (FDs)

PK และ candidate key ทุกตัวกำหนดคอลัมน์ที่เหลือทั้งหมดของตาราง

| ตาราง | FDs |
|---|---|
| `household` | `household_id` → ทุกคอลัมน์ · `login_name` → ทุกคอลัมน์ (candidate key) |
| `admin_account` | `admin_id` → ทุกคอลัมน์ · `username` → ทุกคอลัมน์ (candidate key) |
| `category` | `category_id` → `category_name` · `category_name` → `category_id` (candidate key) |
| `ingredient` | `ingredient_id` → `category_id`, `household_id`, `ingredient_name`, `standard_unit` · {`household_id`, `ingredient_name`} → `ingredient_id`, `category_id`, `standard_unit` |
| `lot` | `lot_id` → `ingredient_id`, `purchase_date`, `expiry_date`, `initial_quantity`, `remaining_quantity` · {`ingredient_id`, `purchase_date`, `expiry_date`} → `lot_id`, `initial_quantity`, `remaining_quantity` |
| `recipe` | `recipe_id` → `household_id`, `recipe_name`, `instructions` · {`household_id`, `recipe_name`} → `recipe_id`, `instructions` |
| `recipe_ingredient` | `recipe_ingredient_id` → `recipe_id`, `ingredient_id`, `quantity_required` · {`recipe_id`, `ingredient_id`} → `recipe_ingredient_id`, `quantity_required` |
| `cooking` | `cooking_id` → `recipe_id`, `recipe_multiplier`, `cooked_at` |
| `lot_deduction` | `deduction_id` → `cooking_id`, `lot_id`, `deducted_quantity` · {`cooking_id`, `lot_id`} → `deduction_id`, `deducted_quantity` |
| `discard` | `discard_id` → `lot_id`, `discarded_quantity`, `discarded_date` |

`cooking` กับ `discard` ไม่มี candidate key อื่นนอกจาก PK เพราะทำสูตรเดิมหรือทิ้งล็อตเดิมซ้ำในวันเดียวกันได้

### 6.2 1NF — ทุกช่องเก็บค่าเดียว ไม่มีกลุ่มข้อมูลซ้ำ

- ทุกตารางมี PK และทุกคอลัมน์เก็บค่าเดียว
- สูตรหนึ่งใช้วัตถุดิบหลายอย่าง: ไม่เก็บเป็นรายการในช่องเดียวของ `recipe` (เช่น `"ไข่ 2, หมู 100"`) แต่แตกเป็นแถวละ 1 วัตถุดิบใน `recipe_ingredient`
- การทำอาหาร 1 ครั้งหักได้หลายล็อต: ไม่เก็บเป็นรายการใน `cooking` แต่แตกเป็นแถวใน `lot_deduction`
- วัตถุดิบมีหน่วยมาตรฐานเดียว ([ADR-004](../docs/DECISIONS.md#adr-004--วัตถุดิบหนึ่งอย่างใช้หน่วยมาตรฐานเดียว)) จึงไม่มีคอลัมน์หน่วยหลายช่อง
- `instructions` เป็นข้อความยาวช่องเดียว ระบบใช้แสดงทั้งก้อน ไม่ค้นหรือแยกเป็นขั้นตอน จึงนับเป็นค่าเดียว

### 6.3 2NF — ไม่มีคอลัมน์ที่ขึ้นกับแค่บางส่วนของ key

PK ทุกตารางเป็นคอลัมน์เดียว จึงไม่มี partial dependency กับ PK แต่ 2NF ต้องเช็คกับ **candidate key ทุกตัว** ตารางที่มี candidate key หลายคอลัมน์มี 5 ตาราง:

| ตาราง | candidate key | คอลัมน์ที่ไม่ใช่ key ขึ้นกับทั้งชุดไหม |
|---|---|---|
| `ingredient` | {`household_id`, `ingredient_name`} | `category_id`, `standard_unit` ต้องรู้ทั้งบ้านและชื่อ ("ไข่" ของ 2 บ้านอาจใช้หน่วยต่างกัน) ✅ |
| `lot` | {`ingredient_id`, `purchase_date`, `expiry_date`} | จำนวนของล็อตต้องรู้ครบทั้ง 3 ค่า (วัตถุดิบเดียวกันซื้อคนละวันเป็นคนละล็อต) ✅ |
| `recipe` | {`household_id`, `recipe_name`} | `instructions` ต้องรู้ทั้งบ้านและชื่อเมนู ✅ |
| `recipe_ingredient` | {`recipe_id`, `ingredient_id`} | `quantity_required` ต้องรู้ทั้งสูตรและวัตถุดิบ (ไข่ในไข่เจียวกับไข่ในข้าวผัดใช้ไม่เท่ากัน) ✅ |
| `lot_deduction` | {`cooking_id`, `lot_id`} | `deducted_quantity` ต้องรู้ทั้งการทำอาหารครั้งนั้นและล็อต ✅ |

ตัวอย่างที่จะผิด 2NF ถ้าออกแบบไม่ระวัง:

- เก็บ `standard_unit` ไว้ใน `recipe_ingredient` → ขึ้นกับแค่ `ingredient_id` ซึ่งเป็นส่วนหนึ่งของ key {`recipe_id`, `ingredient_id`} = partial dependency · จึงเก็บหน่วยไว้ใน `ingredient` ที่เดียว
- เก็บ `cooked_at` ไว้ใน `lot_deduction` → ขึ้นกับแค่ `cooking_id` = partial dependency · จึงเก็บไว้ใน `cooking` ที่เดียว

**Key ที่มีค่าว่าง:** ตามทฤษฎี key ห้ามเป็น NULL แต่ `expiry_date` ว่างได้ จึงใช้ `lot_id` เป็น PK และบังคับ candidate key ด้วย `UNIQUE` แทน · PostgreSQL ปกติถือว่า NULL 2 ตัว "ไม่เท่ากัน" ล็อตไข่ซื้อวันเดียวกันที่ไม่มีวันหมดอายุทั้งคู่จะใส่ซ้ำได้ ซึ่งขัดข้อ 2.4 ("ไม่มีวันหมดอายุทั้งคู่ นับว่าวันหมดอายุเดียวกัน") · `NULLS NOT DISTINCT` (PostgreSQL 15 ขึ้นไป) ทำให้ NULL นับว่าเท่ากัน จึงกันซ้ำได้ตรงกฎ

### 6.4 3NF — ไม่มี transitive dependency

คอลัมน์ที่ไม่ใช่ key ต้องขึ้นกับ key โดยตรง ไม่ผ่านคอลัมน์อื่นที่ไม่ใช่ key

**ข้อ A ของ #40 — สิ่งที่ตัดออก:** ER ก่อน #45 มี `lot.household_id` และ `cooking.household_id`

```text
lot     :  lot_id     → ingredient_id → household_id
cooking :  cooking_id → recipe_id     → household_id
```

- วัตถุดิบเป็นของบ้านเดียวเสมอ (`ingredient_id` → `household_id` ในตาราง `ingredient`) บ้านของล็อตจึงรู้ได้จาก `ingredient_id`
- `ingredient_id` **ไม่ใช่ key ของ `lot`** (วัตถุดิบหนึ่งอย่างมีได้หลายล็อต) `household_id` ใน `lot` จึงขึ้นกับ `lot_id` ผ่าน `ingredient_id` = transitive dependency = ผิด 3NF · `cooking` เป็นแบบเดียวกันผ่าน `recipe_id`
- ปัญหาที่เกิดได้ถ้าเก็บไว้: ใส่ล็อตที่ `household_id` ไม่ตรงกับบ้านของวัตถุดิบได้ (ข้อมูลขัดกันเอง) จึงต้องมีกฎ "ของบ้านเดียวกัน" เพิ่มอีก 2 คู่ และต้องใช้ FK หลายคอลัมน์หรือ trigger คอยกัน
- หลังตัด: บ้านของล็อตหาด้วย `JOIN ingredient` และบ้านของการทำอาหารหาด้วย `JOIN recipe` ผ่าน PK ซึ่งมี index อยู่แล้ว · กฎบ้านเดียวกันเหลือ 2 คู่ (หัวข้อ 5 ข้อ 1 · 2)

**ตารางอื่นที่ออกแบบให้ผ่าน 3NF ตั้งแต่แรก:**

- `ingredient` เก็บแค่ `category_id` ไม่เก็บ `category_name` · ถ้าเก็บจะได้ `ingredient_id` → `category_id` → `category_name`
- `lot` ไม่เก็บ `ingredient_name` หรือ `standard_unit` · ถ้าเก็บจะได้ `lot_id` → `ingredient_id` → `standard_unit` · หน้าเว็บที่ต้องแสดง (เช่น `/fridge` ใน [`../backend/ROUTES.md`](../backend/ROUTES.md)) ได้ค่าจาก JOIN
- `discard` กับ `lot_deduction` ไม่เก็บบ้านหรือวัตถุดิบ รู้ได้ผ่าน `lot → ingredient`
- `household` มี `login_name` → ทุกคอลัมน์ แต่ `login_name` เป็น candidate key จึงไม่ใช่ transitive dependency

สรุป: ทุก determinant ในหัวข้อ 6.1 เป็น candidate key ของตารางตัวเอง **ทั้ง 10 ตารางจึงผ่าน 3NF** (และผ่าน BCNF ด้วย)

### 6.5 คอลัมน์ที่คำนวณจากตารางอื่นได้: `remaining_quantity`

- `remaining_quantity` ขึ้นกับ `lot_id` โดยตรง จึงไม่ผิด 3NF (normal form ดู FD ภายในตารางเดียว)
- แต่ค่าของมันคำนวณได้จากตารางอื่น: `initial_quantity − SUM(lot_deduction.deducted_quantity) − SUM(discard.discarded_quantity)` ของล็อตนั้น = เก็บข้อมูลซ้ำข้ามตาราง
- กฎข้อ 2.4 กำหนดให้ล็อตเก็บจำนวนคงเหลือ และ [ADR-019](../docs/DECISIONS.md#adr-019--ยกเลิกการทำอาหารหรือการทิ้ง--ลบแถว) คืนของด้วยการ `UPDATE` คอลัมน์นี้ · ผลที่ตามมาคือทุกการหัก ทิ้ง และยกเลิก ต้องแก้ `remaining_quantity` ในธุรกรรมเดียวกัน (หัวข้อ 5 ข้อ 6)
- ⬜ เหตุผลที่เลือกเก็บแทนการคำนวณทุกครั้ง ยังไม่ได้เขียนไว้ใน `docs/DECISIONS.md` ต้องตกลงก่อนเขียนบทที่ 5 ของรายงาน

## 7. ลำดับสร้างตาราง

ตารางที่ถูกอ้างอิงต้องสร้างก่อน (ใช้ตอนรวมไฟล์ SQL ขั้น 3)

```text
1. household · admin_account · category
2. ingredient · recipe
3. lot · recipe_ingredient · cooking
4. lot_deduction · discard
```

## 8. เสนอแบ่ง SQL 7 เรื่อง (ADR-018)

ตารางหลักกับตารางที่ผูกกับมัน ใช้เปิด issue SQL คนละใบหลังไฟล์นี้ merge · ยังไม่ได้ตกลงว่าใครรับเรื่องไหน

| เรื่อง | ตาราง | ข้อมูลตัวอย่างที่ควรมีเพิ่มจากกรณีทดสอบ |
|---|---|---|
| 1 | `household` | บ้านที่ใช้งานอยู่ · บ้านที่ถูกปิดบัญชี |
| 2 | `admin_account` | บัญชีผู้ดูแลระบบอย่างน้อย 1 บัญชี |
| 3 | `category` + `ingredient` | ครบ 6 หมวด · วัตถุดิบชื่อเดียวกันในคนละบ้าน · เครื่องปรุง |
| 4 | `lot` | ล็อตหมดอายุแล้ว · ใกล้หมดอายุ 1–3 วัน · ไม่มีวันหมดอายุ · ใช้หรือทิ้งหมดแล้ว (`remaining_quantity = 0`) |
| 5 | `recipe` + `recipe_ingredient` | สูตรที่ของพอ · สูตรที่ของไม่พอ · สูตรที่เครื่องปรุงไม่พอ |
| 6 | `cooking` + `lot_deduction` | ทำอาหาร 1 ครั้งหักหลายล็อต · ทำหลายเท่า · รายการที่จะใช้ทดสอบการยกเลิก |
| 7 | `discard` | ทิ้งบางส่วนของล็อต · ทิ้งหมดล็อต · รายการที่จะใช้ทดสอบการยกเลิก |

- ข้อมูลตัวอย่างรวมทุกเรื่องต้องครบ 5 กรณีใน [`../database/README.md`](../database/README.md#กรณีทดสอบ) · ทุกเรื่องที่มีข้อมูลของบ้านต้องมีอย่างน้อย 2 บ้าน เพื่อทดสอบกรณี "ล็อตของบ้านอื่น"
- เรื่องที่ 4 ถึง 7 ต้องรอตารางในลำดับก่อนหน้า (หัวข้อ 7) merge ก่อนจึงรันทดสอบได้
