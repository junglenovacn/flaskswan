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

from .db import get_db

bp = Blueprint("auth", __name__, url_prefix="/auth")


def login_required(view):
    """视图装饰器，将匿名用户重定向到登录页面。"""

    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))

        return view(**kwargs)

    return wrapped_view


@bp.before_app_request
def load_logged_in_user():
    """如果会话中存储了用户ID，则从数据库加载用户对象到g.user。"""
    user_id = session.get("user_id")

    if user_id is None:
        g.user = None
    else:
        g.user = (
            get_db().execute("SELECT * FROM user WHERE id = ?", (user_id,)).fetchone()
        )


@bp.route("/login", methods=("GET", "POST"))
def login():
    """通过将用户ID添加到会话来登录已注册用户。"""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        error = None
        user = db.execute(
            "SELECT * FROM user WHERE username = ?", (username,)
        ).fetchone()

        if user is None:
            error = "用户名错误。"
        elif not check_password_hash(user["password"], password):
            error = "密码错误。"

        if error is None:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("admin.index"))

        flash(error)

    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    """清除当前会话。"""
    session.clear()
    return redirect(url_for("index"))


@bp.route("/change-password", methods=("GET", "POST"))
@login_required
def change_password():
    """修改密码"""
    if request.method == "POST":
        old_password = request.form["old_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]
        
        db = get_db()
        error = None
        
        if not check_password_hash(g.user["password"], old_password):
            error = "原密码错误。"
        elif not new_password:
            error = "请输入新密码。"
        elif new_password != confirm_password:
            error = "两次输入的密码不一致。"
        elif len(new_password) < 6:
            error = "密码长度至少为6位。"
        
        if error is None:
            db.execute(
                "UPDATE user SET password = ? WHERE id = ?",
                (generate_password_hash(new_password), g.user["id"])
            )
            db.commit()
            flash("密码修改成功，请重新登录。")
            return redirect(url_for("auth.logout"))
        
        flash(error)
    
    return render_template("auth/change_password.html")
