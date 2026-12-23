-- query ของตาราง household: ค้น · เพิ่ม · แก้ · ปิดบัญชี
-- รันหลัง schema/household.sql และ seeds/household.sql
-- ทั้งไฟล์อยู่ในธุรกรรมเดียวและจบด้วย ROLLBACK รันซ้ำได้ ข้อมูลตัวอย่างไม่เปลี่ยน
-- ตอนใช้ใน backend ให้ส่งค่าเป็น parameter ห้ามต่อข้อความเป็น SQL เอง

BEGIN;

-- 1. ค้นบ้านจาก login_name (ใช้ตอนล็อกอิน)
-- ไม่กรองบ้านที่ปิดออก เพราะหน้าล็อกอินต้องแยก "ไม่พบบัญชีนี้" กับ "บัญชีนี้ถูกปิดแล้ว"
SELECT household_id, login_name, password_hash, owner_name, account_status
FROM household
WHERE login_name = 'somchai';

-- 2. เพิ่มบ้าน (ใช้ตอนสมัคร)
-- RETURNING คืนเลขบ้านที่ฐานข้อมูลเพิ่งออกให้
-- ค่า password_hash ข้างล่างเป็นตัวอย่าง ใช้ล็อกอินไม่ได้ ของจริง backend ต้อง hash มาก่อน
INSERT INTO household (login_name, password_hash, owner_name, account_status)
VALUES ('newhome', 'example-hash', 'บ้านใหม่', 'ใช้งาน')
RETURNING household_id, login_name, account_status;

-- 3. แก้ข้อมูลบ้าน
UPDATE household
SET owner_name = 'สมชาย ใจดี'
WHERE household_id = (SELECT household_id FROM household WHERE login_name = 'somchai')
RETURNING household_id, login_name, owner_name;

-- 4. ปิดบัญชีบ้าน: เปลี่ยนสถานะ ไม่ใช้ DELETE เพราะล็อตกับประวัติต้องยังอยู่ (กฎข้อ 2.2)
UPDATE household
SET account_status = 'ปิด'
WHERE household_id = (SELECT household_id FROM household WHERE login_name = 'somsri')
RETURNING household_id, login_name, account_status;

ROLLBACK;
