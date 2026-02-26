from flask import Blueprint
from flask import render_template
from flask import abort

from enterprise.db import get_db

bp = Blueprint("products", __name__, url_prefix="/products")


@bp.route("/")
def index():
    db = get_db()
    categories = db.execute(
        "SELECT id, name FROM category ORDER BY sort, id"
    ).fetchall()
    
    products = db.execute(
        "SELECT p.id, p.name, p.image, p.description, p.price, c.name as category_name"
        " FROM product p LEFT JOIN category c ON p.category_id = c.id"
        " ORDER BY p.sort, p.id DESC"
    ).fetchall()
    
    return render_template("products/index.html", categories=categories, products=products)


@bp.route("/category/<int:category_id>")
def category(category_id):
    db = get_db()
    categories = db.execute(
        "SELECT id, name FROM category ORDER BY sort, id"
    ).fetchall()
    
    current_category = db.execute(
        "SELECT id, name FROM category WHERE id = ?",
        (category_id,)
    ).fetchone()
    
    if current_category is None:
        abort(404)
    
    products = db.execute(
        "SELECT p.id, p.name, p.image, p.description, p.price, c.name as category_name"
        " FROM product p LEFT JOIN category c ON p.category_id = c.id"
        " WHERE p.category_id = ?"
        " ORDER BY p.sort, p.id DESC",
        (category_id,)
    ).fetchall()
    
    return render_template("products/index.html", categories=categories, 
                          products=products, current_category=current_category)


@bp.route("/<int:id>")
def detail(id):
    db = get_db()
    product = db.execute(
        "SELECT p.*, c.name as category_name FROM product p"
        " LEFT JOIN category c ON p.category_id = c.id"
        " WHERE p.id = ?",
        (id,)
    ).fetchone()
    
    if product is None:
        abort(404)
    
    return render_template("products/detail.html", product=product)
