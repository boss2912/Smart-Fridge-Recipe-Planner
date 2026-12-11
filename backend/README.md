# backend/ — Flask + ล็อกอิน

👤 เจตน์ · ไอน์ · กก

> 🟡 **มี route ครบตาม `ROUTES.md` แล้ว ใช้ข้อมูลสมมติ** ([#49](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/49)) · `app.py` มีล็อกอินและสิทธิ์บ้าน/ผู้ดูแลแบบ session (ยังไม่เช็ครหัสผ่าน) · ข้อมูลสมมติอยู่ `mock_data.py` ยังไม่ต่อ database (รอบ 5) · ข้อตกลงหน้าเว็บและ route → [`ROUTES.md`](ROUTES.md) ([#37](https://github.com/boss2912/Smart-Fridge-Recipe-Planner/issues/37)) · วิธีติดตั้งและรัน → [`../INSTALL.md`](../INSTALL.md) — เริ่มพร้อมขั้น 2 ([ADR-008](../docs/DECISIONS.md#adr-008--ทำเป็นเว็บแอปที่ใช้งานได้จริง)) · เป็นงานเพิ่มนอกงานส่ง 4 ชิ้นของอาจารย์ (Lecture 1 หน้า 11)

## หน้าที่

โปรแกรม Flask (Python): รับคำขอที่ [`nginx/`](../nginx/) ส่งต่อมา ตรวจล็อกอินและสิทธิ์ของผู้ใช้ 2 กลุ่ม อ่านและเขียนข้อมูลใน [`database/`](../database/) แล้วส่งหน้าเว็บจาก template ของ [`frontend/`](../frontend/) · วันนำเสนอรันบนเครื่อง 2 คู่กับ PostgreSQL ([ADR-021](../docs/DECISIONS.md#adr-021--รันเว็บแอปและฐานข้อมูลด้วย-docker-compose))

สิ่งที่ส่วนนี้ต้องมี → [ตาราง "แต่ละส่วนต้องมีอะไร" ใน README](../README.md#แต่ละส่วนต้องมีอะไร)

## หมายเหตุเมื่อรันหลัง Nginx (รอบ 5 / รอบ 7)

[`nginx/default.conf.template`](../nginx/default.conf.template) ส่ง header `X-Forwarded-For` (`$remote_addr`) และ `X-Forwarded-Proto` มาให้ Flask — ตอนเพิ่มล็อกอินหรือสร้างลิงก์แบบเต็ม (`url_for(..., _external=True)`) ในรอบ 5 ให้ครอบแอปด้วย `ProxyFix(app.wsgi_app, x_for=1, x_proto=1)` จาก `werkzeug.middleware.proxy_fix` เพื่อให้ Flask อ่าน IP และโปรโตคอลของผู้ใช้จริงแทนค่าของ Nginx
