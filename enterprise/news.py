from flask import Blueprint
from flask import render_template
from flask import abort

from enterprise.db import get_db

bp = Blueprint("news", __name__, url_prefix="/news")


@bp.route("/")
def index():
    db = get_db()
    news = db.execute(
        "SELECT id, title, summary, created FROM news ORDER BY created DESC"
    ).fetchall()
    
    return render_template("news/index.html", news=news)


@bp.route("/<int:id>")
def detail(id):
    db = get_db()
    
    news_item = db.execute(
        "SELECT id, title, summary, content, views, created FROM news WHERE id = ?",
        (id,)
    ).fetchone()
    
    if news_item is None:
        abort(404)
    
    db.execute(
        "UPDATE news SET views = views + 1 WHERE id = ?",
        (id,)
    )
    db.commit()
    
    prev_news = db.execute(
        "SELECT id, title FROM news WHERE id < ? ORDER BY id DESC LIMIT 1",
        (id,)
    ).fetchone()
    
    next_news = db.execute(
        "SELECT id, title FROM news WHERE id > ? ORDER BY id LIMIT 1",
        (id,)
    ).fetchone()
    
    return render_template("news/detail.html", news=news_item, 
                          prev_news=prev_news, next_news=next_news)
