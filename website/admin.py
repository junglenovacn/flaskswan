from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from website import db
from website.models import User, Product, News, Contact, PageContent
from functools import wraps

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('需要管理员权限', 'danger')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('admin.dashboard'))
        flash('用户名或密码错误', 'danger')
    
    return render_template('admin/login.html')

@admin_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    products_count = Product.query.count()
    news_count = News.query.count()
    contacts_count = Contact.query.count()
    unread_contacts = Contact.query.filter_by(is_read=False).count()
    
    return render_template('admin/dashboard.html',
                         products_count=products_count,
                         news_count=news_count,
                         contacts_count=contacts_count,
                         unread_contacts=unread_contacts)

@admin_bp.route('/products')
@login_required
@admin_required
def manage_products():
    products = Product.query.all()
    return render_template('admin/products.html', products=products)

@admin_bp.route('/product/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_product():
    if request.method == 'POST':
        product = Product(
            name=request.form.get('name'),
            description=request.form.get('description'),
            price=request.form.get('price'),
            category=request.form.get('category'),
            is_active=request.form.get('is_active') == 'on'
        )
        db.session.add(product)
        db.session.commit()
        flash('产品创建成功', 'success')
        return redirect(url_for('admin.manage_products'))
    
    return render_template('admin/product_form.html', product=None)

@admin_bp.route('/product/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = request.form.get('price')
        product.category = request.form.get('category')
        product.is_active = request.form.get('is_active') == 'on'
        db.session.commit()
        flash('产品更新成功', 'success')
        return redirect(url_for('admin.manage_products'))
    
    return render_template('admin/product_form.html', product=product)

@admin_bp.route('/product/<int:id>/delete')
@login_required
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('产品删除成功', 'success')
    return redirect(url_for('admin.manage_products'))

@admin_bp.route('/news')
@login_required
@admin_required
def manage_news():
    news = News.query.order_by(News.created_at.desc()).all()
    return render_template('admin/news.html', news=news)

@admin_bp.route('/news/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_news():
    if request.method == 'POST':
        news_item = News(
            title=request.form.get('title'),
            content=request.form.get('content'),
            is_published=request.form.get('is_published') == 'on'
        )
        db.session.add(news_item)
        db.session.commit()
        flash('新闻创建成功', 'success')
        return redirect(url_for('admin.manage_news'))
    
    return render_template('admin/news_form.html', news=None)

@admin_bp.route('/news/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_news(id):
    news_item = News.query.get_or_404(id)
    if request.method == 'POST':
        news_item.title = request.form.get('title')
        news_item.content = request.form.get('content')
        news_item.is_published = request.form.get('is_published') == 'on'
        db.session.commit()
        flash('新闻更新成功', 'success')
        return redirect(url_for('admin.manage_news'))
    
    return render_template('admin/news_form.html', news=news_item)

@admin_bp.route('/news/<int:id>/delete')
@login_required
@admin_required
def delete_news(id):
    news_item = News.query.get_or_404(id)
    db.session.delete(news_item)
    db.session.commit()
    flash('新闻删除成功', 'success')
    return redirect(url_for('admin.manage_news'))

@admin_bp.route('/contacts')
@login_required
@admin_required
def manage_contacts():
    contacts = Contact.query.order_by(Contact.created_at.desc()).all()
    return render_template('admin/contacts.html', contacts=contacts)

@admin_bp.route('/contact/<int:id>/toggle')
@login_required
@admin_required
def toggle_contact_read(id):
    contact = Contact.query.get_or_404(id)
    contact.is_read = not contact.is_read
    db.session.commit()
    return redirect(url_for('admin.manage_contacts'))

@admin_bp.route('/contact/<int:id>/delete')
@login_required
@admin_required
def delete_contact(id):
    contact = Contact.query.get_or_404(id)
    db.session.delete(contact)
    db.session.commit()
    flash('留言删除成功', 'success')
    return redirect(url_for('admin.manage_contacts'))

@admin_bp.route('/pages')
@login_required
@admin_required
def manage_pages():
    pages = PageContent.query.all()
    return render_template('admin/pages.html', pages=pages)

@admin_bp.route('/page/<string:name>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_page(name):
    page = PageContent.query.filter_by(page_name=name).first()
    if not page:
        page = PageContent(page_name=name)
        db.session.add(page)
        db.session.commit()
    
    if request.method == 'POST':
        page.title = request.form.get('title')
        page.content = request.form.get('content')
        db.session.commit()
        flash('页面内容更新成功', 'success')
        return redirect(url_for('admin.manage_pages'))
    
    return render_template('admin/page_form.html', page=page)

@admin_bp.route('/init-admin')
def init_admin():
    if User.query.filter_by(username='admin').first():
        return '管理员已存在'
    
    admin = User(
        username='admin',
        email='admin@example.com',
        is_admin=True
    )
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    return '管理员账号创建成功 - 用户名: admin, 密码: admin123'