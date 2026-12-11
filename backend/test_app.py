import pytest
import app


@pytest.fixture
def client():
    return app.app.test_client()


# จุดที่ 1: ตรวจโครงโปรแกรม
def test_app_structure():
    assert hasattr(app, "app"), "ไม่พบตัวแปร app ใน backend/app.py"
    assert app.FRONTEND_DIR.name == "frontend", "FRONTEND_DIR ต้องชี้โฟลเดอร์ frontend"
    assert app.app.template_folder == str(app.FRONTEND_DIR / "templates"), "template ต้องอยู่ใน frontend/templates"
    assert app.app.static_folder == str(app.FRONTEND_DIR / "static"), "CSS / JS / รูป ต้องอยู่ใน frontend/static"


# จุดที่ 2: ตรวจว่าเปิดหน้าแรกได้
def test_index_page(client):
    res = client.get("/")

    assert res.status_code == 200, f"หน้าแรกต้องตอบ 200 (ค่าที่ได้: {res.status_code})"
    assert "Smart Fridge" in res.get_data(as_text=True), "หน้าแรกต้องมีคำว่า Smart Fridge"


# จุดที่ 3: ตรวจว่า Flask ส่ง CSS จาก frontend/static ได้
def test_css_file(client):
    res = client.get("/static/css/style.css")

    assert res.status_code == 200, f"ไฟล์ CSS ต้องตอบ 200 (ค่าที่ได้: {res.status_code})"
    assert "text/css" in res.content_type, f"ไฟล์ CSS ต้องเป็น text/css (ค่าที่ได้: {res.content_type})"
    res.close()


# ---------------------------------------------------------------------------
# route ทั้งหมดใน ROUTES.md (#49) — ใช้ข้อมูลสมมติใน mock_data.py
# บ้าน somchai (id 1) เป็นเจ้าของ lot 1 · recipe 1 · cooking 1 · discard 1
# บ้าน somsri (id 2) เป็นเจ้าของ lot 7 · recipe 3
# ---------------------------------------------------------------------------

import copy

import mock_data

PUBLIC_PAGES = ["/login", "/register", "/admin/login"]
HOUSEHOLD_PAGES = [
    "/fridge", "/alerts", "/fridge/add", "/lots/1/discard", "/menus", "/recipes/1/cook",
    "/ingredients", "/recipes", "/recipes/new", "/recipes/1/edit", "/history",
]
HOUSEHOLD_POSTS = [
    "/fridge/add", "/lots/1/edit", "/lots/1/delete", "/lots/1/discard", "/recipes/1/cook",
    "/ingredients", "/ingredients/1/edit", "/recipes/new", "/recipes/1/edit",
    "/cookings/1/cancel", "/discards/1/cancel",
]
ADMIN_PAGES = ["/admin/households", "/admin/households/1", "/admin/dashboard"]


@pytest.fixture(autouse=True)
def restore_households():
    # บาง test ปิดบ้านหรือสมัครบ้านใหม่ในหน่วยความจำ · คืนค่าเดิมหลังจบทุก test
    saved = copy.deepcopy(mock_data.household)
    yield
    mock_data.household[:] = saved


def login_household(client, login_name="somchai"):
    return client.post("/login", data={"login_name": login_name, "password": "x"})


def login_admin(client):
    return client.post("/admin/login", data={"username": "admin", "password": "x"})


# จุดที่ 4: หน้าที่ไม่ต้องล็อกอินเปิดได้
@pytest.mark.parametrize("url", PUBLIC_PAGES)
def test_public_pages(client, url):
    assert client.get(url).status_code == 200


# จุดที่ 5: บ้านที่ล็อกอินแล้วเปิดหน้าของบ้านได้ทุกหน้า
@pytest.mark.parametrize("url", HOUSEHOLD_PAGES)
def test_household_pages(client, url):
    login_household(client)
    res = client.get(url)
    assert res.status_code == 200, f"{url} ต้องตอบ 200 (ค่าที่ได้: {res.status_code})"


# จุดที่ 6: ยังไม่ล็อกอิน → พาไปหน้าล็อกอิน · ผู้ดูแลเปิดหน้าของบ้าน → 403
@pytest.mark.parametrize("url", HOUSEHOLD_PAGES)
def test_household_pages_wrong_user(client, url):
    res = client.get(url)
    assert res.status_code == 302 and res.headers["Location"].endswith("/login")
    login_admin(client)
    assert client.get(url).status_code == 403


# จุดที่ 7: ผู้ดูแลเปิดหน้าของผู้ดูแลได้ · ยังไม่ล็อกอิน → หน้าล็อกอินผู้ดูแล · บ้านเปิด → 403
@pytest.mark.parametrize("url", ADMIN_PAGES)
def test_admin_pages(client, url):
    res = client.get(url)
    assert res.status_code == 302 and res.headers["Location"].endswith("/admin/login")
    login_admin(client)
    assert client.get(url).status_code == 200
    client.post("/logout")
    login_household(client)
    assert client.get(url).status_code == 403


# จุดที่ 8: ฟอร์มของบ้านส่งแล้ว redirect กลับ
@pytest.mark.parametrize("url", HOUSEHOLD_POSTS)
def test_household_posts_redirect(client, url):
    login_household(client)
    assert client.post(url).status_code == 302


# จุดที่ 9: id ใน URL ที่เป็นของบ้านอื่น หรือไม่มีอยู่ → 404
@pytest.mark.parametrize("url", ["/lots/7/discard", "/recipes/3/cook", "/recipes/3/edit", "/lots/999/discard"])
def test_other_household_id_is_404(client, url):
    login_household(client, "somchai")
    assert client.get(url).status_code == 404


def test_other_household_cancel_is_404(client):
    login_household(client, "somsri")
    assert client.post("/cookings/1/cancel").status_code == 404
    assert client.post("/discards/1/cancel").status_code == 404


# จุดที่ 10: บ้านที่ถูกปิดล็อกอินไม่ได้ และบ้านที่ถูกปิดระหว่างใช้งานถูกออกจากระบบ
def test_closed_household_cannot_login(client):
    res = login_household(client, "closed")
    assert res.status_code == 200 and "บัญชีนี้ถูกปิดแล้ว" in res.get_data(as_text=True)
    assert client.get("/fridge").status_code == 302


def test_household_closed_while_logged_in(client):
    login_household(client, "somchai")
    assert client.get("/fridge").status_code == 200

    admin = app.app.test_client()
    login_admin(admin)
    admin.post("/admin/households/1/close")

    res = client.get("/fridge")
    assert res.status_code == 302 and res.headers["Location"].endswith("/login")


# จุดที่ 11: สมัครด้วยชื่อที่มีอยู่แล้วไม่ได้ แม้เป็นบ้านที่ถูกปิด
def test_register_duplicate_login_name(client):
    res = client.post("/register", data={"login_name": "closed", "password": "x", "owner_name": "ใหม่"})
    assert "ชื่อนี้ถูกใช้แล้ว" in res.get_data(as_text=True)


# จุดที่ 12: ข้อมูลสมมติแบ่งของใกล้หมดอายุกับหมดอายุแล้วถูก (หมดอายุวันนี้ = หมดอายุแล้ว)
def test_alert_lots():
    near_expiry, expired = mock_data.alert_lots(1)
    assert [r["lot_id"] for r in near_expiry] == [1]
    assert sorted(r["lot_id"] for r in expired) == [2, 6]
