from flask import Blueprint
from flask import render_template

from enterprise.db import get_db

bp = Blueprint("about", __name__, url_prefix="/about")


@bp.route("/")
def index():
    db = get_db()
    page = db.execute(
        "SELECT title, content FROM page WHERE slug = 'about'"
    ).fetchone()
    
    return render_template("about/index.html", page=page)
