from flask import Blueprint
from flask import render_template

from enterprise.db import get_db

bp = Blueprint("home", __name__)


@bp.route("/")
def index():
    db = get_db()
    banners = db.execute(
        "SELECT id, title, image, link FROM banner ORDER BY sort, id DESC LIMIT 3"
    ).fetchall()
    
    products = db.execute(
        "SELECT p.id, p.name, p.image, p.description, p.price, c.name as category_name"
        " FROM product p LEFT JOIN category c ON p.category_id = c.id"
        " ORDER BY p.sort, p.id DESC LIMIT 4"
    ).fetchall()
    
    news = db.execute(
        "SELECT id, title, summary, created FROM news ORDER BY created DESC LIMIT 3"
    ).fetchall()
    
    return render_template("home/index.html", banners=banners, products=products, news=news)
