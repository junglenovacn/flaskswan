from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from company_website.db import get_db

bp = Blueprint('admin_panel', __name__)


def admin_login_required(view):
    """视图装饰器，要求管理员登录"""
    def wrapped_view(**kwargs):
        if g.admin is None:
            return redirect(url_for('auth.login'))
        
        return view(**kwargs)
    
    return wrapped_view


@bp.route('/')
def dashboard():
    """管理后台首页"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    db = get_db()
    
    # 统计数据
    product_count = db.execute('SELECT COUNT(*) FROM product').fetchone()[0]
    news_count = db.execute('SELECT COUNT(*) FROM news').fetchone()[0]
    message_count = db.execute('SELECT COUNT(*) FROM message WHERE is_read = 0').fetchone()[0]
    
    # 最新留言
    messages = db.execute(
        'SELECT * FROM message ORDER BY created DESC LIMIT 5'
    ).fetchall()
    
    return render_template('admin/dashboard.html', 
                         product_count=product_count,
                         news_count=news_count,
                         message_count=message_count,
                         messages=messages)


@bp.route('/company_info', methods=('GET', 'POST'))
def company_info():
    """公司信息管理"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    db = get_db()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        address = request.form['address']
        phone = request.form['phone']
        email = request.form['email']
        website = request.form['website']
        
        error = None
        
        if not name:
            error = '公司名称是必填项'
        
        if error is None:
            # 检查是否已有记录
            existing = db.execute('SELECT id FROM company_info').fetchone()
            
            if existing:
                db.execute(
                    'UPDATE company_info SET name = ?, description = ?, address = ?, '
                    'phone = ?, email = ?, website = ?, updated = CURRENT_TIMESTAMP '
                    'WHERE id = ?',
                    (name, description, address, phone, email, website, existing['id'])
                )
            else:
                db.execute(
                    'INSERT INTO company_info (name, description, address, phone, email, website) '
                    'VALUES (?, ?, ?, ?, ?, ?)',
                    (name, description, address, phone, email, website)
                )
            
            db.commit()
            flash('公司信息已更新')
            return redirect(url_for('admin.company_info'))
        
        flash(error)
    
    company_info = db.execute('SELECT * FROM company_info ORDER BY updated DESC LIMIT 1').fetchone()
    
    return render_template('admin/company_info.html', company_info=company_info)


@bp.route('/products')
def products():
    """产品管理列表"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    db = get_db()
    products = db.execute('SELECT * FROM product ORDER BY updated DESC').fetchall()
    
    return render_template('admin/products.html', products=products)


@bp.route('/product/create', methods=('GET', 'POST'))
def product_create():
    """创建产品"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        image = request.form.get('image', '')
        price = request.form.get('price', 0)
        
        error = None
        
        if not name:
            error = '产品名称是必填项'
        
        if error is None:
            db = get_db()
            db.execute(
                'INSERT INTO product (name, description, image, price) VALUES (?, ?, ?, ?)',
                (name, description, image, price)
            )
            db.commit()
            flash('产品已创建')
            return redirect(url_for('admin_panel.products'))
        
        flash(error)
    
    return render_template('admin/product_form.html')


@bp.route('/product/<int:id>/edit', methods=('GET', 'POST'))
def product_edit(id):
    """编辑产品"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """编辑产品"""
    db = get_db()
    product = db.execute('SELECT * FROM product WHERE id = ?', (id,)).fetchone()
    
    if product is None:
        flash('产品不存在')
        return redirect(url_for('admin_panel.products'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        image = request.form.get('image', '')
        price = request.form.get('price', 0)
        
        error = None
        
        if not name:
            error = '产品名称是必填项'
        
        if error is None:
            db.execute(
                'UPDATE product SET name = ?, description = ?, image = ?, price = ?, '
                'updated = CURRENT_TIMESTAMP WHERE id = ?',
                (name, description, image, price, id)
            )
            db.commit()
            flash('产品已更新')
            return redirect(url_for('admin_panel.products'))
        
        flash(error)
    
    return render_template('admin/product_form.html', product=product)


@bp.route('/product/<int:id>/delete', methods=('POST',))
def product_delete(id):
    """删除产品"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """删除产品"""
    db = get_db()
    db.execute('DELETE FROM product WHERE id = ?', (id,))
    db.commit()
    flash('产品已删除')
    
    return redirect(url_for('admin_panel.products'))


@bp.route('/news')
def news():
    """新闻管理列表"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """新闻管理列表"""
    db = get_db()
    news_list = db.execute('SELECT * FROM news ORDER BY updated DESC').fetchall()
    
    return render_template('admin/news.html', news_list=news_list)


@bp.route('/news/create', methods=('GET', 'POST'))
def news_create():
    """创建新闻"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """创建新闻"""
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        image = request.form.get('image', '')
        
        error = None
        
        if not title:
            error = '新闻标题是必填项'
        
        if error is None:
            db = get_db()
            db.execute(
                'INSERT INTO news (title, content, image) VALUES (?, ?, ?)',
                (title, content, image)
            )
            db.commit()
            flash('新闻已创建')
            return redirect(url_for('admin_panel.news'))
        
        flash(error)
    
    return render_template('admin/news_form.html')


@bp.route('/news/<int:id>/edit', methods=('GET', 'POST'))
def news_edit(id):
    """编辑新闻"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """编辑新闻"""
    db = get_db()
    news_item = db.execute('SELECT * FROM news WHERE id = ?', (id,)).fetchone()
    
    if news_item is None:
        flash('新闻不存在')
        return redirect(url_for('admin_panel.news'))
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        image = request.form.get('image', '')
        
        error = None
        
        if not title:
            error = '新闻标题是必填项'
        
        if error is None:
            db.execute(
                'UPDATE news SET title = ?, content = ?, image = ?, '
                'updated = CURRENT_TIMESTAMP WHERE id = ?',
                (title, content, image, id)
            )
            db.commit()
            flash('新闻已更新')
            return redirect(url_for('admin_panel.news'))
        
        flash(error)
    
    return render_template('admin/news_form.html', news_item=news_item)


@bp.route('/news/<int:id>/delete', methods=('POST',))
def news_delete(id):
    """删除新闻"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """删除新闻"""
    db = get_db()
    db.execute('DELETE FROM news WHERE id = ?', (id,))
    db.commit()
    flash('新闻已删除')
    
    return redirect(url_for('admin_panel.news'))


@bp.route('/messages')
def messages():
    """留言管理"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """留言管理"""
    db = get_db()
    messages = db.execute('SELECT * FROM message ORDER BY created DESC').fetchall()
    
    return render_template('admin/messages.html', messages=messages)


@bp.route('/message/<int:id>/read', methods=('POST',))
def message_read(id):
    """标记留言为已读"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """标记留言为已读"""
    db = get_db()
    db.execute('UPDATE message SET is_read = 1 WHERE id = ?', (id,))
    db.commit()
    
    return redirect(url_for('admin_panel.messages'))


@bp.route('/message/<int:id>/delete', methods=('POST',))
def message_delete(id):
    """删除留言"""
    if g.admin is None:
        return redirect(url_for('auth.login'))
    
    """删除留言"""
    db = get_db()
    db.execute('DELETE FROM message WHERE id = ?', (id,))
    db.commit()
    flash('留言已删除')
    
    return redirect(url_for('admin_panel.messages'))