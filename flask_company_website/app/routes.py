from flask import Blueprint, render_template, request, flash, redirect, url_for
from app.models import Product, News, ContactInfo

bp = Blueprint('frontend', __name__)

@bp.route('/')
def index():
    products = Product.query.filter_by(is_active=True).limit(6).all()
    news_list = News.query.filter_by(is_published=True).order_by(News.published_date.desc()).limit(3).all()
    contact = ContactInfo.query.first() or ContactInfo()
    return render_template('frontend/index.html', 
                         products=products, 
                         news_list=news_list,
                         contact=contact)

@bp.route('/products')
def products():
    category = request.args.get('category')
    if category:
        products = Product.query.filter_by(is_active=True, category=category).all()
    else:
        products = Product.query.filter_by(is_active=True).all()
    
    categories = Product.query.filter_by(is_active=True).with_entities(Product.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    return render_template('frontend/products.html', 
                         products=products, 
                         categories=categories,
                         selected_category=category)

@bp.route('/products/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('frontend/product_detail.html', product=product)

@bp.route('/news')
def news():
    news_list = News.query.filter_by(is_published=True).order_by(News.published_date.desc()).all()
    return render_template('frontend/news.html', news_list=news_list)

@bp.route('/news/<int:news_id>')
def news_detail(news_id):
    news_item = News.query.get_or_404(news_id)
    return render_template('frontend/news_detail.html', news=news_item)

@bp.route('/contact')
def contact():
    contact = ContactInfo.query.first() or ContactInfo()
    return render_template('frontend/contact.html', contact=contact)
