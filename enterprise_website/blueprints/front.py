from flask import Blueprint
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from ..db import (
    Banner, Product, ProductCategory, News, NewsCategory, 
    Message, Page, get_db
)

bp = Blueprint("front", __name__)


@bp.route("/")
def index():
    """首页"""
    banners = Banner.get_active()
    products = Product.get_active(limit=6)
    news = News.get_active(limit=4)
    return render_template("front/index.html", 
                         banners=banners, 
                         products=products, 
                         news=news)


@bp.route("/about")
def about():
    """关于我们"""
    page = Page.get_by_slug("about")
    if page is None:
        abort(404)
    return render_template("front/page.html", page=page)


@bp.route("/products")
def products():
    """产品列表"""
    category_id = request.args.get("category", type=int)
    categories = ProductCategory.get_all()
    
    if category_id:
        products = Product.get_by_category(category_id)
    else:
        products = Product.get_active()
    
    return render_template("front/products.html", 
                         products=products, 
                         categories=categories,
                         current_category=category_id)


@bp.route("/product/<int:id>")
def product_detail(id):
    """产品详情"""
    product = Product.get_by_id(id)
    if product is None or not product["is_active"]:
        abort(404)
    
    # 增加浏览量
    Product.increment_views(id)
    
    # 获取相关产品
    related = Product.get_by_category(product["category_id"])[:4]
    
    return render_template("front/product_detail.html", 
                         product=product, 
                         related=related)


@bp.route("/news")
def news():
    """新闻列表"""
    category_id = request.args.get("category", type=int)
    categories = NewsCategory.get_all()
    
    if category_id:
        news_list = News.get_by_category(category_id)
    else:
        news_list = News.get_active()
    
    return render_template("front/news.html", 
                         news=news_list, 
                         categories=categories,
                         current_category=category_id)


@bp.route("/news/<int:id>")
def news_detail(id):
    """新闻详情"""
    news_item = News.get_by_id(id)
    if news_item is None or not news_item["is_active"]:
        abort(404)
    
    # 增加浏览量
    News.increment_views(id)
    
    # 获取相关新闻
    related = News.get_by_category(news_item["category_id"], limit=4)
    
    return render_template("front/news_detail.html", 
                         news=news_item, 
                         related=related)


@bp.route("/contact", methods=("GET", "POST"))
def contact():
    """联系我们"""
    page = Page.get_by_slug("contact")
    
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form.get("phone", "")
        email = request.form.get("email", "")
        subject = request.form.get("subject", "")
        content = request.form["content"]
        error = None
        
        if not name:
            error = "请输入您的姓名"
        elif not content:
            error = "请输入留言内容"
        
        if error is None:
            db = get_db()
            db.execute(
                """INSERT INTO message (name, phone, email, subject, content) 
                   VALUES (?, ?, ?, ?, ?)""",
                (name, phone, email, subject, content)
            )
            db.commit()
            flash("感谢您的留言，我们会尽快与您联系！")
            return redirect(url_for("front.contact"))
        
        flash(error)
    
    return render_template("front/contact.html", page=page)


@bp.route("/page/<slug>")
def page(slug):
    """通用页面"""
    page = Page.get_by_slug(slug)
    if page is None:
        abort(404)
    return render_template("front/page.html", page=page)
