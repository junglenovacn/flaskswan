from flask import Blueprint, flash, render_template, request, redirect, url_for
from .db import get_db

bp = Blueprint("main", __name__)


def get_site_config():
    db = get_db()
    config = db.execute("SELECT * FROM site_config LIMIT 1").fetchone()
    return config


@bp.route("/")
def index():
    config = get_site_config()
    db = get_db()
    products = db.execute("SELECT * FROM product ORDER BY created DESC LIMIT 6").fetchall()
    news_list = db.execute("SELECT * FROM news ORDER BY created DESC LIMIT 5").fetchall()
    return render_template("main/index.html", config=config, products=products, news_list=news_list)


@bp.route("/products")
def products():
    config = get_site_config()
    db = get_db()
    category = request.args.get("category", "")
    if category:
        products = db.execute("SELECT * FROM product WHERE category = ? ORDER BY created DESC", (category,)).fetchall()
    else:
        products = db.execute("SELECT * FROM product ORDER BY created DESC").fetchall()
    categories = db.execute("SELECT DISTINCT category FROM product").fetchall()
    return render_template("main/products.html", config=config, products=products, categories=categories, current_category=category)


@bp.route("/product/<int:id>")
def product_detail(id):
    config = get_site_config()
    db = get_db()
    product = db.execute("SELECT * FROM product WHERE id = ?", (id,)).fetchone()
    return render_template("main/product_detail.html", config=config, product=product)


@bp.route("/news")
def news():
    config = get_site_config()
    db = get_db()
    news_list = db.execute("SELECT * FROM news ORDER BY created DESC").fetchall()
    return render_template("main/news.html", config=config, news_list=news_list)


@bp.route("/news/<int:id>")
def news_detail(id):
    config = get_site_config()
    db = get_db()
    article = db.execute("SELECT * FROM news WHERE id = ?", (id,)).fetchone()
    return render_template("main/news_detail.html", config=config, article=article)


@bp.route("/about")
def about():
    config = get_site_config()
    return render_template("main/about.html", config=config)


@bp.route("/contact", methods=("GET", "POST"))
def contact():
    config = get_site_config()
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form.get("phone", "")
        message = request.form["message"]
        error = None

        if not name:
            error = "请输入姓名"
        if not message:
            error = "请输入留言内容"

        if error is None:
            db = get_db()
            db.execute(
                "INSERT INTO contact (name, email, phone, message) VALUES (?, ?, ?, ?)",
                (name, email, phone, message)
            )
            db.commit()
            flash("留言提交成功，我们会尽快与您联系！")
            return redirect(url_for("main.contact"))

        flash(error)

    return render_template("main/contact.html", config=config)
