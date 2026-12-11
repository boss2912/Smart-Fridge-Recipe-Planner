"""โปรแกรม Flask ของ Smart Fridge

รันด้วย Docker Compose:  docker compose up -d --build
วิธีติดตั้งอยู่ใน INSTALL.md

template กับ CSS / JS / รูป อยู่ในโฟลเดอร์ frontend/ (ADR-009)
route ทั้งหมดตาม backend/ROUTES.md · ยังไม่ต่อ database ใช้ข้อมูลสมมติจาก mock_data.py (#49)
ฟอร์มที่ส่งแบบ POST ส่วนใหญ่ยังไม่บันทึกอะไร แค่ redirect กลับ · รอบ 5 ค่อยเขียนลง database
"""

import os
from functools import wraps
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, session, url_for

import mock_data as db

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app = Flask(
    __name__,
    template_folder=str(FRONTEND_DIR / "templates"),
    static_folder=str(FRONTEND_DIR / "static"),
)
# session เก็บใน cookie ที่เซ็นด้วยกุญแจนี้ · ค่าเริ่มต้นใช้ตอนพัฒนาเท่านั้น วันเดโมต้องตั้ง SECRET_KEY เอง (รอบ 7)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-not-secret")


# ---------------------------------------------------------------------------
# สิทธิ์ (หัวข้อ "สิทธิ์" ใน ROUTES.md)
# ---------------------------------------------------------------------------

def household_required(view):
    """ใส่ไว้เหนือ route ของบ้าน: ต้องล็อกอินเป็นบ้าน และบ้านยังใช้งานอยู่"""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "admin_id" in session:
            abort(403)  # ผู้ดูแลเปิดหน้าของบ้านไม่ได้
        household_id = session.get("household_id")
        if household_id is None:
            return redirect(url_for("login"))
        # เช็คสถานะทุกคำขอ: บ้านที่ถูกปิดระหว่างใช้งานถูกออกจากระบบ
        the_household = db.find(db.household, "household_id", household_id)
        if the_household is None or the_household["account_status"] != "ใช้งาน":
            session.clear()
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    """ใส่ไว้เหนือ route ของผู้ดูแล: ต้องล็อกอินเป็นผู้ดูแล"""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "household_id" in session:
            abort(403)  # บ้านเปิดหน้า /admin/... ไม่ได้
        if "admin_id" not in session:
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapper


def must_be_mine(owner_household_id):
    """id ใน URL ต้องเป็นของบ้านที่ล็อกอินอยู่ ไม่ใช่ (หรือไม่มี id นี้) → 404"""
    if owner_household_id != session["household_id"]:
        abort(404)


# ---------------------------------------------------------------------------
# ทุกคน
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        # รอบ 4 ยังไม่เช็ครหัสผ่าน · รอบ 5 เทียบกับ password_hash
        the_household = db.find(db.household, "login_name", request.form.get("login_name", "").strip())
        if the_household is None:
            error = "ไม่พบบัญชีนี้"
        elif the_household["account_status"] != "ใช้งาน":
            error = "บัญชีนี้ถูกปิดแล้ว"  # 2.2
        else:
            session.clear()
            session["household_id"] = the_household["household_id"]
            return redirect(url_for("fridge"))
    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        login_name = request.form.get("login_name", "").strip()
        owner_name = request.form.get("owner_name", "").strip()
        if not login_name or not owner_name:
            error = "กรอกให้ครบ"
        elif db.find(db.household, "login_name", login_name) is not None:
            error = "ชื่อนี้ถูกใช้แล้ว"  # ห้ามซ้ำแม้บ้านที่ถูกปิด (2.1)
        else:
            # เก็บในหน่วยความจำ (หายเมื่อรีสตาร์ต) · ชุดวัตถุดิบและสูตรเริ่มต้น (ADR-022) ทำรอบ 5
            new_id = max(h["household_id"] for h in db.household) + 1
            db.household.append({"household_id": new_id, "login_name": login_name,
                                 "owner_name": owner_name, "account_status": "ใช้งาน"})
            return redirect(url_for("login"))
    return render_template("register.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        the_admin = db.find(db.admin_account, "username", request.form.get("username", "").strip())
        if the_admin is None:
            error = "ไม่พบบัญชีนี้"
        else:
            session.clear()
            session["admin_id"] = the_admin["admin_id"]
            return redirect(url_for("admin_households"))
    return render_template("admin_login.html", error=error)


# ---------------------------------------------------------------------------
# บ้าน — ตู้เย็นและของเข้าตู้
# ---------------------------------------------------------------------------

@app.route("/fridge")
@household_required
def fridge():
    return render_template("fridge.html", lots=db.fridge_lots(session["household_id"]))


@app.route("/alerts")
@household_required
def alerts():
    near_expiry, expired = db.alert_lots(session["household_id"])
    return render_template("alerts.html", near_expiry=near_expiry, expired=expired)


@app.route("/fridge/add", methods=["GET", "POST"])
@household_required
def fridge_add():
    if request.method == "POST":
        return redirect(url_for("fridge"))  # รอบ 5: บันทึกล็อต
    return render_template("fridge_add.html", ingredients=db.ingredients_of(session["household_id"]),
                           today=db.TODAY)


@app.route("/lots/<int:lot_id>/edit", methods=["POST"])
@household_required
def lot_edit(lot_id):
    must_be_mine(db.household_of_lot(lot_id))
    return redirect(url_for("fridge"))  # รอบ 5: แก้จำนวน


@app.route("/lots/<int:lot_id>/delete", methods=["POST"])
@household_required
def lot_delete(lot_id):
    must_be_mine(db.household_of_lot(lot_id))
    return redirect(url_for("fridge"))  # รอบ 5: ลบล็อต


@app.route("/lots/<int:lot_id>/discard", methods=["GET", "POST"])
@household_required
def lot_discard(lot_id):
    must_be_mine(db.household_of_lot(lot_id))
    if request.method == "POST":
        return redirect(url_for("fridge"))  # รอบ 5: บันทึกการทิ้ง
    the_lot = db.lot_row(db.find(db.lot, "lot_id", lot_id))
    return render_template("lot_discard.html", lot=the_lot, today=db.TODAY)


# ---------------------------------------------------------------------------
# บ้าน — เมนูและทำอาหาร
# ---------------------------------------------------------------------------

@app.route("/menus")
@household_required
def menus():
    return render_template("menus.html", menus=db.menus_of(session["household_id"]))


@app.route("/recipes/<int:recipe_id>/cook", methods=["GET", "POST"])
@household_required
def recipe_cook(recipe_id):
    must_be_mine(db.household_of_recipe(recipe_id))
    if request.method == "POST":
        return redirect(url_for("history"))  # รอบ 5: หักของ + บันทึกประวัติ
    return render_template("recipe_cook.html", recipe=db.recipe_detail(recipe_id),
                           seasonings=db.seasonings_of(session["household_id"]))


# ---------------------------------------------------------------------------
# บ้าน — วัตถุดิบและสูตร
# ---------------------------------------------------------------------------

@app.route("/ingredients", methods=["GET", "POST"])
@household_required
def ingredients():
    if request.method == "POST":
        return redirect(url_for("ingredients"))  # รอบ 5: เพิ่มวัตถุดิบ
    return render_template("ingredients.html", ingredients=db.ingredients_of(session["household_id"]),
                           categories=db.category)


@app.route("/ingredients/<int:ingredient_id>/edit", methods=["POST"])
@household_required
def ingredient_edit(ingredient_id):
    must_be_mine(db.household_of_ingredient(ingredient_id))
    return redirect(url_for("ingredients"))  # รอบ 5: แก้วัตถุดิบ


@app.route("/recipes")
@household_required
def recipes():
    return render_template("recipes.html", recipes=db.recipes_of(session["household_id"]))


@app.route("/recipes/new", methods=["GET", "POST"])
@household_required
def recipe_new():
    if request.method == "POST":
        return redirect(url_for("recipes"))  # รอบ 5: บันทึกสูตร
    # recipe = None บอก template ว่าเป็นฟอร์มสร้างใหม่ (ใช้ไฟล์เดียวกับหน้าแก้)
    return render_template("recipe_form.html", recipe=None, items=[],
                           ingredients=db.ingredients_of(session["household_id"]))


@app.route("/recipes/<int:recipe_id>/edit", methods=["GET", "POST"])
@household_required
def recipe_edit(recipe_id):
    must_be_mine(db.household_of_recipe(recipe_id))
    if request.method == "POST":
        return redirect(url_for("recipes"))  # รอบ 5: แก้สูตร
    the_recipe = db.recipe_detail(recipe_id)
    return render_template("recipe_form.html", recipe=the_recipe, items=the_recipe["items"],
                           ingredients=db.ingredients_of(session["household_id"]))


# ---------------------------------------------------------------------------
# บ้าน — ประวัติ
# ---------------------------------------------------------------------------

@app.route("/history")
@household_required
def history():
    cookings, discards, summary = db.history_of(session["household_id"])
    return render_template("history.html", cookings=cookings, discards=discards, summary=summary)


@app.route("/cookings/<int:cooking_id>/cancel", methods=["POST"])
@household_required
def cooking_cancel(cooking_id):
    must_be_mine(db.household_of_cooking(cooking_id))
    return redirect(url_for("history"))  # รอบ 5: คืนของ + ลบแถว (ADR-019)


@app.route("/discards/<int:discard_id>/cancel", methods=["POST"])
@household_required
def discard_cancel(discard_id):
    must_be_mine(db.household_of_discard(discard_id))
    return redirect(url_for("history"))  # รอบ 5: คืนของ + ลบแถว (ADR-019)


# ---------------------------------------------------------------------------
# ผู้ดูแลระบบ
# ---------------------------------------------------------------------------

@app.route("/admin/households")
@admin_required
def admin_households():
    return render_template("admin_households.html", households=db.households_by_status("ใช้งาน"),
                           closed_households=db.households_by_status("ปิด"))


@app.route("/admin/households/<int:household_id>")
@admin_required
def admin_household(household_id):
    the_household = db.find(db.household, "household_id", household_id)
    if the_household is None:
        abort(404)
    return render_template("admin_household.html", household=the_household,
                           lots=db.fridge_lots(household_id))


def set_household_status(household_id, status):
    the_household = db.find(db.household, "household_id", household_id)
    if the_household is None:
        abort(404)
    the_household["account_status"] = status  # เก็บในหน่วยความจำ · รอบ 5 เป็น UPDATE


@app.route("/admin/households/<int:household_id>/close", methods=["POST"])
@admin_required
def admin_household_close(household_id):
    set_household_status(household_id, "ปิด")
    return redirect(url_for("admin_households"))


@app.route("/admin/households/<int:household_id>/reopen", methods=["POST"])
@admin_required
def admin_household_reopen(household_id):
    set_household_status(household_id, "ใช้งาน")
    return redirect(url_for("admin_households"))


@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    return render_template("admin_dashboard.html", **db.DASHBOARD)
