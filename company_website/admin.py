from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

bp = Blueprint("admin", __name__)


@bp.route("/dashboard")
@login_required
def dashboard():
    """Admin dashboard showing statistics."""
    db = get_db()
    
    product_count = db.execute("SELECT COUNT(*) as count FROM product").fetchone()["count"]
    news_count = db.execute("SELECT COUNT(*) as count FROM news").fetchone()["count"]
    message_count = db.execute("SELECT COUNT(*) as count FROM message WHERE status = 'unread'").fetchone()["count"]
    
    recent_messages = db.execute(
        "SELECT * FROM message ORDER BY created DESC LIMIT 5"
    ).fetchall()
    
    return render_template("admin/dashboard.html", 
                         product_count=product_count,
                         news_count=news_count,
                         message_count=message_count,
                         recent_messages=recent_messages)


@bp.route("/products")
@login_required
def products():
    """List all products."""
    db = get_db()
    products = db.execute("SELECT * FROM product ORDER BY created DESC").fetchall()
    return render_template("admin/products.html", products=products)


@bp.route("/products/create", methods=("GET", "POST"))
@login_required
def create_product():
    """Create a new product."""
    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        price = request.form["price"]
        category = request.form["category"]
        image = request.form.get("image", "")
        error = None

        if not name:
            error = "Product name is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO product (name, description, price, category, image) VALUES (?, ?, ?, ?, ?)",
                (name, description, price, category, image),
            )
            db.commit()
            return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html")


@bp.route("/products/<int:id>/update", methods=("GET", "POST"))
@login_required
def update_product(id):
    """Update a product."""
    product = get_product(id)

    if request.method == "POST":
        name = request.form["name"]
        description = request.form["description"]
        price = request.form["price"]
        category = request.form["category"]
        image = request.form.get("image", "")
        error = None

        if not name:
            error = "Product name is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE product SET name = ?, description = ?, price = ?, category = ?, image = ?, updated = CURRENT_TIMESTAMP WHERE id = ?",
                (name, description, price, category, image, id),
            )
            db.commit()
            return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", product=product)


@bp.route("/products/<int:id>/delete", methods=("POST",))
@login_required
def delete_product(id):
    """Delete a product."""
    get_product(id)
    db = get_db()
    db.execute("DELETE FROM product WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.products"))


def get_product(id):
    """Get a product by id."""
    product = get_db().execute(
        "SELECT * FROM product WHERE id = ?", (id,)
    ).fetchone()

    if product is None:
        abort(404, f"Product id {id} doesn't exist.")

    return product


@bp.route("/news")
@login_required
def news():
    """List all news."""
    db = get_db()
    news_list = db.execute(
        "SELECT n.*, u.username FROM news n LEFT JOIN user u ON n.author_id = u.id ORDER BY n.created DESC"
    ).fetchall()
    return render_template("admin/news.html", news_list=news_list)


@bp.route("/news/create", methods=("GET", "POST"))
@login_required
def create_news():
    """Create a new news article."""
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        summary = request.form.get("summary", "")
        image = request.form.get("image", "")
        error = None

        if not title:
            error = "Title is required."
        elif not content:
            error = "Content is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO news (title, content, summary, image, author_id) VALUES (?, ?, ?, ?, ?)",
                (title, content, summary, image, g.user["id"]),
            )
            db.commit()
            return redirect(url_for("admin.news"))

    return render_template("admin/news_form.html")


@bp.route("/news/<int:id>/update", methods=("GET", "POST"))
@login_required
def update_news(id):
    """Update a news article."""
    news_item = get_news(id)

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        summary = request.form.get("summary", "")
        image = request.form.get("image", "")
        error = None

        if not title:
            error = "Title is required."
        elif not content:
            error = "Content is required."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE news SET title = ?, content = ?, summary = ?, image = ?, updated = CURRENT_TIMESTAMP WHERE id = ?",
                (title, content, summary, image, id),
            )
            db.commit()
            return redirect(url_for("admin.news"))

    return render_template("admin/news_form.html", news=news_item)


@bp.route("/news/<int:id>/delete", methods=("POST",))
@login_required
def delete_news(id):
    """Delete a news article."""
    get_news(id)
    db = get_db()
    db.execute("DELETE FROM news WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.news"))


def get_news(id):
    """Get a news article by id."""
    news_item = get_db().execute(
        "SELECT * FROM news WHERE id = ?", (id,)
    ).fetchone()

    if news_item is None:
        abort(404, f"News id {id} doesn't exist.")

    return news_item


@bp.route("/messages")
@login_required
def messages():
    """List all messages."""
    db = get_db()
    messages = db.execute("SELECT * FROM message ORDER BY created DESC").fetchall()
    return render_template("admin/messages.html", messages=messages)


@bp.route("/messages/<int:id>/view")
@login_required
def view_message(id):
    """View a message."""
    db = get_db()
    message = db.execute("SELECT * FROM message WHERE id = ?", (id,)).fetchone()
    
    if message is None:
        abort(404, f"Message id {id} doesn't exist.")
    
    db.execute("UPDATE message SET status = 'read' WHERE id = ?", (id,))
    db.commit()
    
    return render_template("admin/message_detail.html", message=message)


@bp.route("/messages/<int:id>/delete", methods=("POST",))
@login_required
def delete_message(id):
    """Delete a message."""
    db = get_db()
    db.execute("DELETE FROM message WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("admin.messages"))
