-- household: บัญชีบ้าน (กฎข้อ 2.1 · design/relational-schema.md หัวข้อ 3.1)
-- ต้องสร้างก่อน ingredient และ recipe เพราะ 2 ตารางนั้นอ้างถึงตารางนี้

CREATE TABLE household (
    household_id   integer GENERATED ALWAYS AS IDENTITY,
    login_name     text NOT NULL,
    password_hash  text NOT NULL,  -- เก็บเฉพาะค่าที่ hash แล้ว ห้ามเก็บรหัสผ่านจริง
    owner_name     text NOT NULL,
    account_status text NOT NULL,

    CONSTRAINT household_pk PRIMARY KEY (household_id),

    -- ห้ามซ้ำแม้บ้านเดิมถูกปิดบัญชีแล้ว
    CONSTRAINT household_login_name_unique UNIQUE (login_name),

    -- btrim ตัดช่องว่างหัวท้ายก่อนเทียบ จึงกันได้ทั้งข้อความว่างและช่องว่างล้วน
    CONSTRAINT household_login_name_not_blank CHECK (btrim(login_name) <> ''),
    CONSTRAINT household_owner_name_not_blank CHECK (btrim(owner_name) <> ''),

    CONSTRAINT household_account_status_valid CHECK (account_status IN ('ใช้งาน', 'ปิด'))
);
