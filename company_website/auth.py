from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)
from werkzeug.security import check_password_hash, generate_password_hash

from company_website.db import get_db

bp = Blueprint('auth', __name__, url_prefix='/auth')


@bp.route('/login', methods=('GET', 'POST'))
def login():
    """管理员登录"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None
        
        admin = db.execute(
            'SELECT * FROM admin WHERE username = ?', (username,)
        ).fetchone()
        
        if admin is None:
            error = '用户名不存在'
        elif not check_password_hash(admin['password'], password):
            error = '密码不正确'
            
        if error is None:
            session.clear()
            session['admin_id'] = admin['id']
            return redirect(url_for('admin_panel.dashboard'))
        
        flash(error)
    
    return render_template('auth/login.html')


@bp.route('/logout')
def logout():
    """管理员登出"""
    session.clear()
    return redirect(url_for('main.index'))


@bp.before_app_request
def load_logged_in_admin():
    """如果已登录，则将管理员信息加载到g.admin中"""
    admin_id = session.get('admin_id')
    
    if admin_id is None:
        g.admin = None
    else:
        g.admin = get_db().execute(
            'SELECT * FROM admin WHERE id = ?', (admin_id,)
        ).fetchone()


def login_required(view):
    """视图装饰器，要求登录"""
    def wrapped_view(**kwargs):
        if g.admin is None:
            return redirect(url_for('auth.login'))
        
        return view(**kwargs)
    
    return wrapped_view