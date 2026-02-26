from flask import Blueprint
from flask import render_template
from flask import request
from flask import flash
from flask import redirect
from flask import url_for

from enterprise.db import get_db

bp = Blueprint("contact", __name__, url_prefix="/contact")


@bp.route("/", methods=("GET", "POST"))
def index():
    db = get_db()
    page = db.execute(
        "SELECT title, content FROM page WHERE slug = 'contact'"
    ).fetchone()
    
    if request.method == "POST":
        name = request.form["name"]
        email = request.form.get("email", "")
        phone = request.form.get("phone", "")
        company = request.form.get("company", "")
        content = request.form["content"]
        error = None
        
        if not name:
            error = "姓名不能为空"
        elif not content:
            error = "留言内容不能为空"
        
        if error is None:
            db.execute(
                "INSERT INTO message (name, email, phone, company, content) VALUES (?, ?, ?, ?, ?)",
                (name, email, phone, company, content)
            )
            db.commit()
            flash("留言提交成功！我们会尽快与您联系。", "success")
            return redirect(url_for("contact.index"))
        
        flash(error, "error")
    
    return render_template("contact/index.html", page=page)
