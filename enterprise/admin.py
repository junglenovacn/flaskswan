from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from .auth import admin_required
from .db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/dashboard")
@admin_required
def dashboard():
    db = get_db()
    product_count = db.execute("SELECT COUNT(*) as count FROM product").fetchone()["count"]
    news_count = db.execute("SELECT COUNT(*) as count FROM news").fetchone()["count"]
    contact_count = db.execute("SELECT COUNT(*) as count FROM contact").fetchone()["count"]
    recent_contacts = db.execute("SELECT * FROM contact ORDER BY created DESC LIMIT 5").fetchall()
    return render_template("admin/dashboard.html", 
                           product_count=product_count, 
                           news_count=news_count,
                           contact_count=contact_count,
                           recent_contacts=recent_contacts)


@bp.route("/products")
@admin_required
def products():
    db = get_db()
    products = db.execute("SELECT * FROM product ORDER BY created DESC").fetchall()
    return render_template("admin/products.html", products=products)


@bp.route("/product/create", methods=("GET", "POST"))
@admin_required
def create_product():
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description", "")
        price = request.form.get("price", 0)
        image = request.form.get("image", "")
        category = request.form.get("category", "")
        error = None

        if not name:
            error = "产品名称不能为空"

        if error is None:
            db = get_db()
            db.execute(
                "INSERT INTO product (name, description, price, image, category) VALUES (?, ?, ?, ?, ?)",
                (name, description, float(price) if price else 0, image, category)
            )
            db.commit()
            return redirect(url_for("admin.products"))

        flash(error)

    return render_template("admin/product_form.html", product=None)


@bp.route("/product/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def edit_product(id):
    db = get_db()
    product = db.execute("SELECT * FROM product WHERE id = ?", (id,)).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description", "")
        price = request.form.get("price", 0)
        image = request.form.get("image", "")
        category = request.form.get("category", "")
        error = None

        if not name:
            error = "产品名称不能为空"

        if error is None:
            db.execute(
                "UPDATE product SET name=?, description=?, price=?, image=?, category=? WHERE id=?",
                (name, description, float(price) if price else 0, image, category, id)
            )
            db.commit()
            return redirect(url_for("admin.products"))

        flash(error)

    return render_template("admin/product_form.html", product=product)


@bp.route("/product/<int:id>/delete", methods=("POST",))
@admin_required
def delete_product(id):
    db = get_db()
    db.execute("DELETE FROM product WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.products"))


@bp.route("/news")
@admin_required
def news():
    db = get_db()
    news_list = db.execute("SELECT * FROM news ORDER BY created DESC").fetchall()
    return render_template("admin/news.html", news_list=news_list)


@bp.route("/news/create", methods=("GET", "POST"))
@admin_required
def create_news():
    if request.method == "POST":
        title = request.form["title"]
        content = request.form.get("content", "")
        author = request.form.get("author", "")
        error = None

        if not title:
            error = "新闻标题不能为空"

        if error is None:
            db = get_db()
            db.execute(
                "INSERT INTO news (title, content, author) VALUES (?, ?, ?)",
                (title, content, author)
            )
            db.commit()
            return redirect(url_for("admin.news"))

        flash(error)

    return render_template("admin/news_form.html", article=None)


@bp.route("/news/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def edit_news(id):
    db = get_db()
    article = db.execute("SELECT * FROM news WHERE id = ?", (id,)).fetchone()

    if request.method == "POST":
        title = request.form["title"]
        content = request.form.get("content", "")
        author = request.form.get("author", "")
        error = None

        if not title:
            error = "新闻标题不能为空"

        if error is None:
            db.execute(
                "UPDATE news SET title=?, content=?, author=? WHERE id=?",
                (title, content, author, id)
            )
            db.commit()
            return redirect(url_for("admin.news"))

        flash(error)

    return render_template("admin/news_form.html", article=article)


@bp.route("/news/<int:id>/delete", methods=("POST",))
@admin_required
def delete_news(id):
    db = get_db()
    db.execute("DELETE FROM news WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.news"))


@bp.route("/contacts")
@admin_required
def contacts():
    db = get_db()
    contacts = db.execute("SELECT * FROM contact ORDER BY created DESC").fetchall()
    return render_template("admin/contacts.html", contacts=contacts)


@bp.route("/contacts/<int:id>/delete", methods=("POST",))
@admin_required
def delete_contact(id):
    db = get_db()
    db.execute("DELETE FROM contact WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.contacts"))


@bp.route("/settings", methods=("GET", "POST"))
@admin_required
def settings():
    db = get_db()
    config = db.execute("SELECT * FROM site_config LIMIT 1").fetchone()

    if request.method == "POST":
        site_name = request.form.get("site_name", "")
        site_desc = request.form.get("site_desc", "")
        address = request.form.get("address", "")
        phone = request.form.get("phone", "")
        email = request.form.get("email", "")
        about_content = request.form.get("about_content", "")

        db.execute(
            "UPDATE site_config SET site_name=?, site_desc=?, address=?, phone=?, email=?, about_content=? WHERE id=?",
            (site_name, site_desc, address, phone, email, about_content, config["id"])
        )
        db.commit()
        flash("设置已保存")
        return redirect(url_for("admin.settings"))

    return render_template("admin/settings.html", config=config)


@bp.route("/users")
@admin_required
def users():
    db = get_db()
    users = db.execute("SELECT id, username, is_admin FROM user").fetchall()
    return render_template("admin/users.html", users=users)


@bp.route("/user/create", methods=("GET", "POST"))
@admin_required
def create_user():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        is_admin = 1 if request.form.get("is_admin") else 0
        error = None

        if not username:
            error = "用户名不能为空"
        elif not password:
            error = "密码不能为空"

        if error is None:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO user (username, password, is_admin) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), is_admin)
                )
                db.commit()
                return redirect(url_for("admin.users"))
            except db.IntegrityError:
                error = "用户名已存在"

        flash(error)

    return render_template("admin/user_form.html", user=None)


@bp.route("/user/<int:id>/delete", methods=("POST",))
@admin_required
def delete_user(id):
    if id == g.user["id"]:
        flash("不能删除当前登录用户")
        return redirect(url_for("admin.users"))
    
    db = get_db()
    db.execute("DELETE FROM user WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.users"))
