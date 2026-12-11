# frontend/ — หน้าเว็บ

👤 บอส · ภีม · ภูมิ · แบงค์

> 🟡 **มีโครงแล้ว** ([#11](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/11)) · template อยู่ `templates/` (`base.html` = โครงทุกหน้า) · ทุกหน้าใน `ROUTES.md` มีไฟล์แล้ว ([#49](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/49)) · หน้าหลักฝั่งบ้าน 7 หน้าทำแล้วตาม #9 ([#47](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/47)): `login` `register` `fridge` `fridge_add` `alerts` `menus` `recipe_cook` ใช้โครง `household_base.html` (หมวดซ้าย · ค้นหาบนกลาง · ปุ่ม 3 ขีด) · หน้าที่เหลือยังเป็นหน้าเปล่า · CSS / JS / รูป อยู่ `static/` (JS มีไฟล์เดียว `js/basket.js` ใช้กับตะกร้า) · ข้อตกลงหน้าเว็บและ route → [`../backend/ROUTES.md`](../backend/ROUTES.md) ([#37](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/37)) · วิธีรัน → [`../INSTALL.md`](../INSTALL.md) — เริ่มพร้อมขั้น 2 ([ADR-008](../docs/DECISIONS.md#adr-008--ทำเป็นเว็บแอปที่ใช้งานได้จริง)) · เป็นงานเพิ่มนอกงานส่ง 4 ชิ้นของอาจารย์ (Lecture 1 หน้า 11)

## หน้าที่

หน้าเว็บที่ผู้ใช้ทั้ง 2 กลุ่มเปิดผ่านเบราว์เซอร์ เขียนเป็น template HTML + CSS ที่ Flask ใน [`backend/`](../backend/) เติมข้อมูลแล้วส่งผ่าน [`nginx/`](../nginx/) · ใช้ JavaScript เฉพาะที่จำเป็น ([ADR-009](../docs/DECISIONS.md#adr-009--เลือกภาษาและวิธีรันเว็บแอป))

สิ่งที่ส่วนนี้ต้องมี → [ตาราง "แต่ละส่วนต้องมีอะไร" ใน README](../README.md#แต่ละส่วนต้องมีอะไร)
