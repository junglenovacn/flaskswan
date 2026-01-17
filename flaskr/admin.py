from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash

from .db import get_db

bp = Blueprint('admin', __name__, url_prefix='/admin')


@bp.before_request
def check_login():
    if 'user_id' not in session and request.endpoint not in ['admin.login']:
        return redirect(url_for('admin.login'))


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        user = db.execute(
            'SELECT * FROM user WHERE username = ?',
            (username,)
        ).fetchone()
        
        if user is None:
            flash('用户名或密码错误')
        else:
            # 为了兼容旧的密码（明文）和新的密码（哈希），这里进行两种方式的验证
            if user['password'] == password or (len(user['password']) > 20 and check_password_hash(user['password'], password)):
                session.clear()
                session['user_id'] = user['id']
                return redirect(url_for('admin.index'))
            else:
                flash('用户名或密码错误')
    return render_template('admin/login.html')


@bp.route('/logout')
def logout():
    session.clear()
    flash('已退出登录')
    return redirect(url_for('admin.login'))


@bp.route('/')
def index():
    db = get_db()
    products_count = db.execute('SELECT COUNT(*) FROM product').fetchone()[0]
    categories_count = db.execute('SELECT COUNT(*) FROM category').fetchone()[0]
    contacts_count = db.execute('SELECT COUNT(*) FROM contact').fetchone()[0]
    return render_template('admin/index.html', products_count=products_count, categories_count=categories_count, contacts_count=contacts_count)


@bp.route('/products')
def products():
    db = get_db()
    products = db.execute(
        'SELECT p.id, p.name, p.description, p.price, p.image, c.name as category_name'
        ' FROM product p JOIN category c ON p.category_id = c.id'
        ' ORDER BY p.created_at DESC'
    ).fetchall()
    return render_template('admin/products.html', products=products)


@bp.route('/products/add', methods=['GET', 'POST'])
def add_product():
    db = get_db()
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        image = request.form['image']
        category_id = request.form['category_id']
        
        db.execute(
            'INSERT INTO product (name, description, price, image, category_id) VALUES (?, ?, ?, ?, ?)',
            (name, description, price, image, category_id)
        )
        db.commit()
        flash('产品已添加')
        return redirect(url_for('admin.products'))
    categories = db.execute('SELECT * FROM category ORDER BY name').fetchall()
    return render_template('admin/add_product.html', categories=categories)


@bp.route('/products/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    db = get_db()
    product = db.execute('SELECT * FROM product WHERE id = ?', (id,)).fetchone()
    if product is None:
        flash('产品不存在')
        return redirect(url_for('admin.products'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        image = request.form['image']
        category_id = request.form['category_id']
        
        db.execute(
            'UPDATE product SET name = ?, description = ?, price = ?, image = ?, category_id = ? WHERE id = ?',
            (name, description, price, image, category_id, id)
        )
        db.commit()
        flash('产品已更新')
        return redirect(url_for('admin.products'))
    
    categories = db.execute('SELECT * FROM category ORDER BY name').fetchall()
    return render_template('admin/edit_product.html', product=product, categories=categories)


@bp.route('/products/delete/<int:id>')
def delete_product(id):
    db = get_db()
    db.execute('DELETE FROM product WHERE id = ?', (id,))
    db.commit()
    flash('产品已删除')
    return redirect(url_for('admin.products'))


@bp.route('/categories')
def categories():
    db = get_db()
    categories = db.execute('SELECT * FROM category ORDER BY name').fetchall()
    return render_template('admin/categories.html', categories=categories)


@bp.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        db = get_db()
        db.execute(
            'INSERT INTO category (name, description) VALUES (?, ?)',
            (name, description)
        )
        db.commit()
        flash('分类已添加')
        return redirect(url_for('admin.categories'))
    return render_template('admin/add_category.html')


@bp.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    db = get_db()
    category = db.execute('SELECT * FROM category WHERE id = ?', (id,)).fetchone()
    if category is None:
        flash('分类不存在')
        return redirect(url_for('admin.categories'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        db.execute(
            'UPDATE category SET name = ?, description = ? WHERE id = ?',
            (name, description, id)
        )
        db.commit()
        flash('分类已更新')
        return redirect(url_for('admin.categories'))
    
    return render_template('admin/edit_category.html', category=category)


@bp.route('/categories/delete/<int:id>')
def delete_category(id):
    db = get_db()
    db.execute('DELETE FROM category WHERE id = ?', (id,))
    db.commit()
    flash('分类已删除')
    return redirect(url_for('admin.categories'))


@bp.route('/contacts')
def contacts():
    db = get_db()
    contacts = db.execute('SELECT * FROM contact ORDER BY created_at DESC').fetchall()
    return render_template('admin/contacts.html', contacts=contacts)


@bp.route('/contacts/delete/<int:id>')
def delete_contact(id):
    db = get_db()
    db.execute('DELETE FROM contact WHERE id = ?', (id,))
    db.commit()
    flash('留言已删除')
    return redirect(url_for('admin.contacts'))


@bp.route('/about', methods=['GET', 'POST'])
def about():
    db = get_db()
    about = db.execute('SELECT * FROM about ORDER BY id DESC LIMIT 1').fetchone()
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        
        if about:
            db.execute(
                'UPDATE about SET title = ?, content = ? WHERE id = ?',
                (title, content, about['id'])
            )
        else:
            db.execute(
                'INSERT INTO about (title, content) VALUES (?, ?)',
                (title, content)
            )
        db.commit()
        flash('关于我们已更新')
        return redirect(url_for('admin.about'))
    
    return render_template('admin/about.html', about=about)
