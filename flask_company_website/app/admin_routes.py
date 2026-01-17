from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User, Product, News, ContactInfo
from werkzeug.utils import secure_filename
import os

bp = Blueprint('admin', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash('登录成功！', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('用户名或密码错误', 'danger')
    
    return render_template('admin/login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已退出登录', 'info')
    return redirect(url_for('admin.login'))

@bp.route('/')
@login_required
def dashboard():
    product_count = Product.query.filter_by(is_active=True).count()
    news_count = News.query.filter_by(is_published=True).count()
    user_count = User.query.count()
    
    return render_template('admin/dashboard.html',
                         product_count=product_count,
                         news_count=news_count,
                         user_count=user_count)

@bp.route('/products')
@login_required
def products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/products.html', products=products)

@bp.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        product = Product(
            name=request.form['name'],
            description=request.form['description'],
            price=float(request.form['price']),
            category=request.form.get('category', ''),
            is_active=request.form.get('is_active', False) == 'on'
        )
        
        db.session.add(product)
        db.session.commit()
        flash('产品添加成功！', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/product_form.html', product=None)

@bp.route('/products/<int:product_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        product.name = request.form['name']
        product.description = request.form['description']
        product.price = float(request.form['price'])
        product.category = request.form.get('category', '')
        product.is_active = request.form.get('is_active', False) == 'on'
        
        db.session.commit()
        flash('产品更新成功！', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/product_form.html', product=product)

@bp.route('/products/<int:product_id>/delete', methods=['POST'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('产品已删除', 'success')
    return redirect(url_for('admin.products'))

@bp.route('/news')
@login_required
def news_list():
    news_list = News.query.order_by(News.created_at.desc()).all()
    return render_template('admin/news.html', news_list=news_list)

@bp.route('/news/add', methods=['GET', 'POST'])
@login_required
def add_news():
    if request.method == 'POST':
        news_item = News(
            title=request.form['title'],
            content=request.form['content'],
            summary=request.form.get('summary', ''),
            is_published=request.form.get('is_published', False) == 'on'
        )
        
        db.session.add(news_item)
        db.session.commit()
        flash('新闻添加成功！', 'success')
        return redirect(url_for('admin.news_list'))
    
    return render_template('admin/news_form.html', news=None)

@bp.route('/news/<int:news_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_news(news_id):
    news_item = News.query.get_or_404(news_id)
    
    if request.method == 'POST':
        news_item.title = request.form['title']
        news_item.content = request.form['content']
        news_item.summary = request.form.get('summary', '')
        news_item.is_published = request.form.get('is_published', False) == 'on'
        
        db.session.commit()
        flash('新闻更新成功！', 'success')
        return redirect(url_for('admin.news_list'))
    
    return render_template('admin/news_form.html', news=news_item)

@bp.route('/news/<int:news_id>/delete', methods=['POST'])
@login_required
def delete_news(news_id):
    news_item = News.query.get_or_404(news_id)
    db.session.delete(news_item)
    db.session.commit()
    flash('新闻已删除', 'success')
    return redirect(url_for('admin.news_list'))

@bp.route('/contact', methods=['GET', 'POST'])
@login_required
def contact():
    contact = ContactInfo.query.first()
    if not contact:
        contact = ContactInfo()
    
    if request.method == 'POST':
        contact.company_name = request.form['company_name']
        contact.address = request.form['address']
        contact.phone = request.form['phone']
        contact.email = request.form['email']
        contact.website = request.form['website']
        contact.description = request.form['description']
        
        if not contact.id:
            db.session.add(contact)
        db.session.commit()
        flash('联系信息更新成功！', 'success')
    
    return render_template('admin/contact.html', contact=contact)
