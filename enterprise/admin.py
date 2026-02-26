import functools

from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import session
from flask import url_for
from werkzeug.security import check_password_hash
from werkzeug.security import generate_password_hash

from enterprise.db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.admin is None:
            return redirect(url_for("admin.login"))
        return view(**kwargs)
    return wrapped_view


@bp.before_app_request
def load_logged_in_admin():
    admin_id = session.get("admin_id")
    if admin_id is None:
        g.admin = None
    else:
        g.admin = get_db().execute(
            "SELECT * FROM admin WHERE id = ?", (admin_id,)
        ).fetchone()


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        error = None
        admin = db.execute(
            "SELECT * FROM admin WHERE username = ?", (username,)
        ).fetchone()

        if admin is None:
            error = "用户名不存在"
        elif not check_password_hash(admin["password"], password):
            error = "密码错误"

        if error is None:
            session.clear()
            session["admin_id"] = admin["id"]
            return redirect(url_for("admin.index"))

        flash(error, "error")

    return render_template("admin/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin.login"))


@bp.route("/")
@admin_login_required
def index():
    db = get_db()
    stats = db.execute(
        "SELECT (SELECT COUNT(*) FROM product) as product_count,"
        " (SELECT COUNT(*) FROM news) as news_count,"
        " (SELECT COUNT(*) FROM message) as message_count,"
        " (SELECT COUNT(*) FROM category) as category_count"
    ).fetchone()
    
    recent_messages = db.execute(
        "SELECT id, name, content, created FROM message ORDER BY created DESC LIMIT 5"
    ).fetchall()
    
    return render_template("admin/index.html", stats=stats, messages=recent_messages)


@bp.route("/products")
@admin_login_required
def products():
    db = get_db()
    products = db.execute(
        "SELECT p.*, c.name as category_name FROM product p"
        " LEFT JOIN category c ON p.category_id = c.id"
        " ORDER BY p.sort, p.id DESC"
    ).fetchall()
    return render_template("admin/products.html", products=products)


@bp.route("/product/create", methods=("GET", "POST"))
@admin_login_required
def product_create():
    db = get_db()
    categories = db.execute("SELECT id, name FROM category ORDER BY sort").fetchall()
    
    if request.method == "POST":
        name = request.form["name"]
        category_id = request.form["category_id"]
        image = request.form.get("image", "")
        description = request.form.get("description", "")
        content = request.form.get("content", "")
        price = request.form.get("price", 0)
        sort = request.form.get("sort", 0)
        
        error = None
        if not name:
            error = "产品名称不能为空"
        
        if error is None:
            db.execute(
                "INSERT INTO product (name, category_id, image, description, content, price, sort) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (name, category_id, image, description, content, price, sort)
            )
            db.commit()
            flash("产品添加成功", "success")
            return redirect(url_for("admin.products"))
        
        flash(error, "error")
    
    return render_template("admin/product_form.html", categories=categories, product=None)


@bp.route("/product/<int:id>/edit", methods=("GET", "POST"))
@admin_login_required
def product_edit(id):
    db = get_db()
    categories = db.execute("SELECT id, name FROM category ORDER BY sort").fetchall()
    product = db.execute("SELECT * FROM product WHERE id = ?", (id,)).fetchone()
    
    if product is None:
        flash("产品不存在", "error")
        return redirect(url_for("admin.products"))
    
    if request.method == "POST":
        name = request.form["name"]
        category_id = request.form["category_id"]
        image = request.form.get("image", "")
        description = request.form.get("description", "")
        content = request.form.get("content", "")
        price = request.form.get("price", 0)
        sort = request.form.get("sort", 0)
        
        error = None
        if not name:
            error = "产品名称不能为空"
        
        if error is None:
            db.execute(
                "UPDATE product SET name=?, category_id=?, image=?, description=?, content=?, price=?, sort=? WHERE id=?",
                (name, category_id, image, description, content, price, sort, id)
            )
            db.commit()
            flash("产品更新成功", "success")
            return redirect(url_for("admin.products"))
        
        flash(error, "error")
    
    return render_template("admin/product_form.html", categories=categories, product=product)


@bp.route("/product/<int:id>/delete", methods=("POST",))
@admin_login_required
def product_delete(id):
    db = get_db()
    db.execute("DELETE FROM product WHERE id = ?", (id,))
    db.commit()
    flash("产品删除成功", "success")
    return redirect(url_for("admin.products"))


@bp.route("/news")
@admin_login_required
def news_list():
    db = get_db()
    news = db.execute(
        "SELECT id, title, views, created FROM news ORDER BY created DESC"
    ).fetchall()
    return render_template("admin/news.html", news=news)


@bp.route("/news/create", methods=("GET", "POST"))
@admin_login_required
def news_create():
    if request.method == "POST":
        title = request.form["title"]
        summary = request.form.get("summary", "")
        content = request.form.get("content", "")
        image = request.form.get("image", "")
        
        error = None
        if not title:
            error = "新闻标题不能为空"
        
        if error is None:
            db = get_db()
            db.execute(
                "INSERT INTO news (title, summary, content, image) VALUES (?, ?, ?, ?)",
                (title, summary, content, image)
            )
            db.commit()
            flash("新闻添加成功", "success")
            return redirect(url_for("admin.news_list"))
        
        flash(error, "error")
    
    return render_template("admin/news_form.html", news_item=None)


@bp.route("/news/<int:id>/edit", methods=("GET", "POST"))
@admin_login_required
def news_edit(id):
    db = get_db()
    news_item = db.execute("SELECT * FROM news WHERE id = ?", (id,)).fetchone()
    
    if news_item is None:
        flash("新闻不存在", "error")
        return redirect(url_for("admin.news_list"))
    
    if request.method == "POST":
        title = request.form["title"]
        summary = request.form.get("summary", "")
        content = request.form.get("content", "")
        image = request.form.get("image", "")
        
        error = None
        if not title:
            error = "新闻标题不能为空"
        
        if error is None:
            db.execute(
                "UPDATE news SET title=?, summary=?, content=?, image=? WHERE id=?",
                (title, summary, content, image, id)
            )
            db.commit()
            flash("新闻更新成功", "success")
            return redirect(url_for("admin.news_list"))
        
        flash(error, "error")
    
    return render_template("admin/news_form.html", news_item=news_item)


@bp.route("/news/<int:id>/delete", methods=("POST",))
@admin_login_required
def news_delete(id):
    db = get_db()
    db.execute("DELETE FROM news WHERE id = ?", (id,))
    db.commit()
    flash("新闻删除成功", "success")
    return redirect(url_for("admin.news_list"))


@bp.route("/messages")
@admin_login_required
def messages():
    db = get_db()
    messages = db.execute(
        "SELECT id, name, email, phone, company, content, created"
        " FROM message ORDER BY created DESC"
    ).fetchall()
    return render_template("admin/messages.html", messages=messages)


@bp.route("/message/<int:id>/delete", methods=("POST",))
@admin_login_required
def message_delete(id):
    db = get_db()
    db.execute("DELETE FROM message WHERE id = ?", (id,))
    db.commit()
    flash("留言删除成功", "success")
    return redirect(url_for("admin.messages"))


@bp.route("/categories")
@admin_login_required
def categories():
    db = get_db()
    categories = db.execute(
        "SELECT c.*, (SELECT COUNT(*) FROM product p WHERE p.category_id = c.id) as product_count"
        " FROM category c ORDER BY c.sort, c.id"
    ).fetchall()
    return render_template("admin/categories.html", categories=categories)


@bp.route("/category/create", methods=("GET", "POST"))
@admin_login_required
def category_create():
    if request.method == "POST":
        name = request.form["name"]
        sort = request.form.get("sort", 0)
        
        error = None
        if not name:
            error = "分类名称不能为空"
        
        if error is None:
            db = get_db()
            db.execute(
                "INSERT INTO category (name, sort) VALUES (?, ?)",
                (name, sort)
            )
            db.commit()
            flash("分类添加成功", "success")
            return redirect(url_for("admin.categories"))
        
        flash(error, "error")
    
    return render_template("admin/category_form.html", category=None)


@bp.route("/category/<int:id>/edit", methods=("GET", "POST"))
@admin_login_required
def category_edit(id):
    db = get_db()
    category = db.execute("SELECT * FROM category WHERE id = ?", (id,)).fetchone()
    
    if category is None:
        flash("分类不存在", "error")
        return redirect(url_for("admin.categories"))
    
    if request.method == "POST":
        name = request.form["name"]
        sort = request.form.get("sort", 0)
        
        error = None
        if not name:
            error = "分类名称不能为空"
        
        if error is None:
            db.execute(
                "UPDATE category SET name=?, sort=? WHERE id=?",
                (name, sort, id)
            )
            db.commit()
            flash("分类更新成功", "success")
            return redirect(url_for("admin.categories"))
        
        flash(error, "error")
    
    return render_template("admin/category_form.html", category=category)


@bp.route("/category/<int:id>/delete", methods=("POST",))
@admin_login_required
def category_delete(id):
    db = get_db()
    product_count = db.execute(
        "SELECT COUNT(*) as count FROM product WHERE category_id = ?",
        (id,)
    ).fetchone()
    
    if product_count["count"] > 0:
        flash("该分类下还有产品，不能删除", "error")
    else:
        db.execute("DELETE FROM category WHERE id = ?", (id,))
        db.commit()
        flash("分类删除成功", "success")
    return redirect(url_for("admin.categories"))


@bp.route("/pages")
@admin_login_required
def pages():
    db = get_db()
    pages = db.execute("SELECT id, slug, title, updated FROM page ORDER BY id").fetchall()
    return render_template("admin/pages.html", pages=pages)


@bp.route("/page/<slug>/edit", methods=("GET", "POST"))
@admin_login_required
def page_edit(slug):
    db = get_db()
    page = db.execute("SELECT * FROM page WHERE slug = ?", (slug,)).fetchone()
    
    if page is None:
        flash("页面不存在", "error")
        return redirect(url_for("admin.pages"))
    
    if request.method == "POST":
        title = request.form["title"]
        content = request.form.get("content", "")
        
        error = None
        if not title:
            error = "页面标题不能为空"
        
        if error is None:
            db.execute(
                "UPDATE page SET title=?, content=?, updated=CURRENT_TIMESTAMP WHERE slug=?",
                (title, content, slug)
            )
            db.commit()
            flash("页面更新成功", "success")
            return redirect(url_for("admin.pages"))
        
        flash(error, "error")
    
    return render_template("admin/page_form.html", page=page)


@bp.route("/banners")
@admin_login_required
def banners():
    db = get_db()
    banners = db.execute("SELECT * FROM banner ORDER BY sort, id DESC").fetchall()
    return render_template("admin/banners.html", banners=banners)


@bp.route("/banner/create", methods=("GET", "POST"))
@admin_login_required
def banner_create():
    if request.method == "POST":
        title = request.form.get("title", "")
        image = request.form["image"]
        link = request.form.get("link", "")
        sort = request.form.get("sort", 0)
        
        error = None
        if not image:
            error = "图片地址不能为空"
        
        if error is None:
            db = get_db()
            db.execute(
                "INSERT INTO banner (title, image, link, sort) VALUES (?, ?, ?, ?)",
                (title, image, link, sort)
            )
            db.commit()
            flash("轮播图添加成功", "success")
            return redirect(url_for("admin.banners"))
        
        flash(error, "error")
    
    return render_template("admin/banner_form.html", banner=None)


@bp.route("/banner/<int:id>/edit", methods=("GET", "POST"))
@admin_login_required
def banner_edit(id):
    db = get_db()
    banner = db.execute("SELECT * FROM banner WHERE id = ?", (id,)).fetchone()
    
    if banner is None:
        flash("轮播图不存在", "error")
        return redirect(url_for("admin.banners"))
    
    if request.method == "POST":
        title = request.form.get("title", "")
        image = request.form["image"]
        link = request.form.get("link", "")
        sort = request.form.get("sort", 0)
        
        error = None
        if not image:
            error = "图片地址不能为空"
        
        if error is None:
            db.execute(
                "UPDATE banner SET title=?, image=?, link=?, sort=? WHERE id=?",
                (title, image, link, sort, id)
            )
            db.commit()
            flash("轮播图更新成功", "success")
            return redirect(url_for("admin.banners"))
        
        flash(error, "error")
    
    return render_template("admin/banner_form.html", banner=banner)


@bp.route("/banner/<int:id>/delete", methods=("POST",))
@admin_login_required
def banner_delete(id):
    db = get_db()
    db.execute("DELETE FROM banner WHERE id = ?", (id,))
    db.commit()
    flash("轮播图删除成功", "success")
    return redirect(url_for("admin.banners"))


@bp.route("/password", methods=("GET", "POST"))
@admin_login_required
def password():
    if request.method == "POST":
        old_password = request.form["old_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]
        
        error = None
        if not old_password or not new_password:
            error = "请填写完整信息"
        elif not check_password_hash(g.admin["password"], old_password):
            error = "原密码错误"
        elif new_password != confirm_password:
            error = "两次输入的新密码不一致"
        elif len(new_password) < 6:
            error = "新密码长度不能少于6位"
        
        if error is None:
            db = get_db()
            db.execute(
                "UPDATE admin SET password = ? WHERE id = ?",
                (generate_password_hash(new_password), g.admin["id"])
            )
            db.commit()
            flash("密码修改成功，请重新登录", "success")
            return redirect(url_for("admin.logout"))
        
        flash(error, "error")
    
    return render_template("admin/password.html")
