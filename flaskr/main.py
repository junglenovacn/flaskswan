from flask import Blueprint, render_template, request, redirect, url_for, flash

from .db import get_db

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    db = get_db()
    products = db.execute(
        'SELECT p.id, p.name, p.description, p.price, p.image, c.name as category_name'
        ' FROM product p JOIN category c ON p.category_id = c.id'
        ' ORDER BY p.created_at DESC'
    ).fetchall()
    return render_template('main/index.html', products=products)


@bp.route('/about')
def about():
    db = get_db()
    about = db.execute('SELECT * FROM about ORDER BY id DESC LIMIT 1').fetchone()
    return render_template('main/about.html', about=about)


@bp.route('/products')
def products():
    db = get_db()
    category_id = request.args.get('category_id')
    if category_id:
        products = db.execute(
            'SELECT p.id, p.name, p.description, p.price, p.image, c.name as category_name'
            ' FROM product p JOIN category c ON p.category_id = c.id'
            ' WHERE p.category_id = ?'
            ' ORDER BY p.created_at DESC',
            (category_id,)
        ).fetchall()
    else:
        products = db.execute(
            'SELECT p.id, p.name, p.description, p.price, p.image, c.name as category_name'
            ' FROM product p JOIN category c ON p.category_id = c.id'
            ' ORDER BY p.created_at DESC'
        ).fetchall()
    categories = db.execute('SELECT * FROM category ORDER BY name').fetchall()
    return render_template('main/products.html', products=products, categories=categories)


@bp.route('/product/<int:id>')
def product_detail(id):
    db = get_db()
    product = db.execute(
        'SELECT p.id, p.name, p.description, p.price, p.image, c.name as category_name'
        ' FROM product p JOIN category c ON p.category_id = c.id'
        ' WHERE p.id = ?',
        (id,)
    ).fetchone()
    if product is None:
        flash('产品不存在')
        return redirect(url_for('main.index'))
    return render_template('main/product_detail.html', product=product)


@bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        subject = request.form['subject']
        message = request.form['message']
        
        db = get_db()
        db.execute(
            'INSERT INTO contact (name, email, subject, message) VALUES (?, ?, ?, ?)',
            (name, email, subject, message)
        )
        db.commit()
        flash('留言已提交')
        return redirect(url_for('main.contact'))
    return render_template('main/contact.html')
