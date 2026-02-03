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

from ..db import Admin, get_db

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.before_app_request
def load_logged_in_user():
    """加载已登录用户到 g 对象"""
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = Admin.get_by_id(user_id)


def admin_required(view):
    """管理员权限装饰器"""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return wrapped_view


@bp.route("/login", methods=("GET", "POST"))
def login():
    """管理员登录"""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        error = None
        
        user = Admin.get_by_username(username)
        
        if user is None:
            error = "用户名或密码错误"
        elif not check_password_hash(user["password"], password):
            error = "用户名或密码错误"
        
        if error is None:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("admin.dashboard"))
        
        flash(error)
    
    return render_template("admin/login.html")


@bp.route("/logout")
def logout():
    """退出登录"""
    session.clear()
    return redirect(url_for("front.index"))


@bp.route("/change-password", methods=("GET", "POST"))
@admin_required
def change_password():
    """修改密码"""
    if request.method == "POST":
        old_password = request.form["old_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]
        error = None
        
        if not check_password_hash(g.user["password"], old_password):
            error = "原密码错误"
        elif new_password != confirm_password:
            error = "两次输入的新密码不一致"
        elif len(new_password) < 6:
            error = "新密码长度不能少于6位"
        
        if error is None:
            db = get_db()
            db.execute(
                "UPDATE admin SET password = ? WHERE id = ?",
                (generate_password_hash(new_password), g.user["id"])
            )
            db.commit()
            flash("密码修改成功，请重新登录")
            return redirect(url_for("auth.logout"))
        
        flash(error)
    
    return render_template("admin/change_password.html")
