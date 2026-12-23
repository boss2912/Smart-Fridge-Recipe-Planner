-- ข้อมูลตัวอย่างของ household: 3 บ้าน ชื่อตรงกับ backend/mock_data.py
--
-- somchai  บ้านหลักที่ใช้ทดสอบ
-- somsri   บ้านที่ 2 ใช้ทดสอบกรณี "ล็อตของบ้านอื่น"
-- closed   บ้านที่ปิดบัญชีแล้ว: ต้องล็อกอินไม่ได้ และสมัครด้วยชื่อนี้ซ้ำไม่ได้
--
-- รหัสผ่านของทั้ง 3 บ้านคือ demo1234 (ใช้ทดสอบเท่านั้น) hash ด้วย generate_password_hash ของ Werkzeug
-- ไฟล์อื่นที่ต้องใช้ household_id ให้หาจาก login_name อย่าเขียนเลขเอง:
--   (SELECT household_id FROM household WHERE login_name = 'somchai')

INSERT INTO household (login_name, password_hash, owner_name, account_status)
VALUES
    ('somchai',
     'scrypt:32768:8:1$m95Wl6s0pzL8IuSj$15d25de5db97a5cf2b1b0848e132b6a9d3a08a5a652635ddd4e15534eab1ed1c9be86e7694db00132e4bb9418178c851877b60526e7da2be2cf9a804ca66eb8b',
     'สมชาย', 'ใช้งาน'),
    ('somsri',
     'scrypt:32768:8:1$8ik9dLmsWaGdqwD5$51ac2299dd1863c21a16c4436698a541f7cfed87f9dfc113453543fe1d5118b303a1897e229c313d80ae78446c26043c39e2d999f12e938032fdf1d2b054afa7',
     'สมศรี', 'ใช้งาน'),
    ('closed',
     'scrypt:32768:8:1$pRqpOwejjvXINMA1$abcb5d8e9c2c61016d77a9d3352737253f1f6574bbfe6e88fac485c6f4dab0ca2efa2a1829d751dd90c230ae917a92e626108f436e36d0e0b7a88e594a08f31b',
     'บ้านที่ปิดแล้ว', 'ปิด');
