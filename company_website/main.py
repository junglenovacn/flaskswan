from flask import Blueprint
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for

from .db import get_db

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    """Home page."""
    db = get_db()
    
    featured_products = db.execute(
        "SELECT * FROM product ORDER BY created DESC LIMIT 6"
    ).fetchall()
    
    latest_news = db.execute(
        "SELECT * FROM news ORDER BY created DESC LIMIT 3"
    ).fetchall()
    
    return render_template("main/index.html", 
                         featured_products=featured_products,
                         latest_news=latest_news)


@bp.route("/about")
def about():
    """About us page."""
    return render_template("main/about.html")


@bp.route("/products")
def products():
    """Products page."""
    db = get_db()
    category = request.args.get("category", "")
    
    if category:
        products = db.execute(
            "SELECT * FROM product WHERE category = ? ORDER BY created DESC",
            (category,)
        ).fetchall()
    else:
        products = db.execute(
            "SELECT * FROM product ORDER BY created DESC"
        ).fetchall()
    
    categories = db.execute(
        "SELECT DISTINCT category FROM product WHERE category IS NOT NULL"
    ).fetchall()
    
    return render_template("main/products.html", 
                         products=products,
                         categories=categories,
                         current_category=category)


@bp.route("/products/<int:id>")
def product_detail(id):
    """Product detail page."""
    db = get_db()
    product = db.execute(
        "SELECT * FROM product WHERE id = ?", (id,)
    ).fetchone()
    
    if product is None:
        flash("Product not found.")
        return redirect(url_for("main.products"))
    
    return render_template("main/product_detail.html", product=product)


@bp.route("/news")
def news():
    """News page."""
    db = get_db()
    news_list = db.execute(
        "SELECT * FROM news ORDER BY created DESC"
    ).fetchall()
    
    return render_template("main/news.html", news_list=news_list)


@bp.route("/news/<int:id>")
def news_detail(id):
    """News detail page."""
    db = get_db()
    news_item = db.execute(
        "SELECT n.*, u.username FROM news n LEFT JOIN user u ON n.author_id = u.id WHERE n.id = ?",
        (id,)
    ).fetchone()
    
    if news_item is None:
        flash("News not found.")
        return redirect(url_for("main.news"))
    
    return render_template("main/news_detail.html", news=news_item)


@bp.route("/contact", methods=("GET", "POST"))
def contact():
    """Contact page."""
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form.get("phone", "")
        subject = request.form.get("subject", "")
        content = request.form["content"]
        error = None

        if not name:
            error = "Name is required."
        elif not email:
            error = "Email is required."
        elif not content:
            error = "Message is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO message (name, email, phone, subject, content) VALUES (?, ?, ?, ?, ?)",
                (name, email, phone, subject, content),
            )
            db.commit()
            flash("Your message has been sent successfully!")
            return redirect(url_for("main.contact"))

    return render_template("main/contact.html")
