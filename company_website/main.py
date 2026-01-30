from flask import Blueprint, render_template, request, redirect, url_for, flash
from company_website.db import get_db

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    """首页"""
    db = get_db()
    company_info = db.execute('SELECT * FROM company_info ORDER BY updated DESC LIMIT 1').fetchone()
    products = db.execute('SELECT * FROM product ORDER BY updated DESC LIMIT 6').fetchall()
    news = db.execute('SELECT * FROM news ORDER BY updated DESC LIMIT 3').fetchall()
    
    return render_template('main/index.html', 
                         company_info=company_info, 
                         products=products, 
                         news=news)


@bp.route('/about')
def about():
    """关于我们"""
    db = get_db()
    company_info = db.execute('SELECT * FROM company_info ORDER BY updated DESC LIMIT 1').fetchone()
    
    return render_template('main/about.html', company_info=company_info)


@bp.route('/products')
def products():
    """产品展示"""
    db = get_db()
    products = db.execute('SELECT * FROM product ORDER BY updated DESC').fetchall()
    
    return render_template('main/products.html', products=products)


@bp.route('/product/<int:id>')
def product_detail(id):
    """产品详情"""
    db = get_db()
    product = db.execute('SELECT * FROM product WHERE id = ?', (id,)).fetchone()
    
    if product is None:
        flash('产品不存在')
        return redirect(url_for('main.products'))
    
    return render_template('main/product_detail.html', product=product)


@bp.route('/news')
def news():
    """新闻动态"""
    db = get_db()
    news_list = db.execute('SELECT * FROM news ORDER BY updated DESC').fetchall()
    
    return render_template('main/news.html', news_list=news_list)


@bp.route('/news/<int:id>')
def news_detail(id):
    """新闻详情"""
    db = get_db()
    news_item = db.execute('SELECT * FROM news WHERE id = ?', (id,)).fetchone()
    
    if news_item is None:
        flash('新闻不存在')
        return redirect(url_for('main.news'))
    
    return render_template('main/news_detail.html', news_item=news_item)


@bp.route('/contact', methods=('GET', 'POST'))
def contact():
    """联系我们"""
    if request.method == 'POST':
        name = request.form['name']
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')
        subject = request.form.get('subject', '')
        content = request.form['content']
        
        db = get_db()
        error = None
        
        if not name:
            error = '姓名是必填项'
        elif not content:
            error = '留言内容是必填项'
        
        if error is None:
            db.execute(
                'INSERT INTO message (name, email, phone, subject, content) VALUES (?, ?, ?, ?, ?)',
                (name, email, phone, subject, content)
            )
            db.commit()
            flash('留言已提交，我们会尽快回复您！')
            return redirect(url_for('main.contact'))
        
        flash(error)
    
    db = get_db()
    company_info = db.execute('SELECT * FROM company_info ORDER BY updated DESC LIMIT 1').fetchone()
    
    return render_template('main/contact.html', company_info=company_info)