from flask import Blueprint, render_template, request, flash, redirect, url_for
from website import db
from website.models import Product, News, Contact, PageContent

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    products = Product.query.filter_by(is_active=True).limit(4).all()
    news = News.query.filter_by(is_published=True).order_by(News.created_at.desc()).limit(3).all()
    return render_template('index.html', products=products, news=news)

@main_bp.route('/about')
def about():
    content = PageContent.query.filter_by(page_name='about').first()
    return render_template('about.html', content=content)

@main_bp.route('/products')
def products():
    category = request.args.get('category')
    if category:
        products = Product.query.filter_by(is_active=True, category=category).all()
    else:
        products = Product.query.filter_by(is_active=True).all()
    return render_template('products.html', products=products, category=category)

@main_bp.route('/product/<int:id>')
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template('product_detail.html', product=product)

@main_bp.route('/news')
def news_list():
    news = News.query.filter_by(is_published=True).order_by(News.created_at.desc()).all()
    return render_template('news.html', news=news)

@main_bp.route('/news/<int:id>')
def news_detail(id):
    news_item = News.query.get_or_404(id)
    news_item.views += 1
    db.session.commit()
    return render_template('news_detail.html', news=news_item)

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        message = request.form.get('message')
        
        contact = Contact(name=name, email=email, phone=phone, message=message)
        db.session.add(contact)
        db.session.commit()
        
        flash('留言提交成功，我们会尽快联系您！', 'success')
        return redirect(url_for('main.contact'))
    
    content = PageContent.query.filter_by(page_name='contact').first()
    return render_template('contact.html', content=content)