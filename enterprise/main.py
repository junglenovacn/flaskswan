from flask import Blueprint
from flask import render_template
from flask import request
from flask import flash
from flask import redirect
from flask import url_for

from .db import (
    CompanyInfo, News, Product, Service, 
    Message, Banner, Page, get_db
)

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    """首页"""
    company = CompanyInfo.get()
    banners = Banner.get_list()
    featured_products = Product.get_list(featured_only=True, limit=6)
    latest_news = News.get_list(limit=4)
    services = Service.get_list(limit=4)
    
    return render_template(
        "main/index.html",
        company=company,
        banners=banners,
        featured_products=featured_products,
        latest_news=latest_news,
        services=services
    )


@bp.route("/about")
def about():
    """关于我们"""
    company = CompanyInfo.get()
    page = Page.get_by_slug("about")
    return render_template("main/page.html", company=company, page=page)


@bp.route("/news")
def news_list():
    """新闻列表"""
    company = CompanyInfo.get()
    category_id = request.args.get("category", type=int)
    
    # 获取分类列表
    db = get_db()
    categories = db.execute("SELECT * FROM news_category ORDER BY sort_order").fetchall()
    
    # 获取新闻列表
    news_items = News.get_list(category_id=category_id)
    
    return render_template(
        "main/news_list.html",
        company=company,
        news_items=news_items,
        categories=categories,
        current_category=category_id
    )


@bp.route("/news/<int:id>")
def news_detail(id):
    """新闻详情"""
    company = CompanyInfo.get()
    news = News.get_by_id(id)
    
    if news is None:
        flash("新闻不存在。")
        return redirect(url_for("main.news_list"))
    
    # 增加浏览量
    News.increment_views(id)
    
    # 获取相关新闻
    db = get_db()
    related_news = db.execute(
        """SELECT id, title, created FROM news 
           WHERE category_id = ? AND id != ? AND is_published = 1
           ORDER BY created DESC LIMIT 5""",
        (news["category_id"], id)
    ).fetchall()
    
    return render_template(
        "main/news_detail.html",
        company=company,
        news=news,
        related_news=related_news
    )


@bp.route("/products")
def product_list():
    """产品列表"""
    company = CompanyInfo.get()
    category_id = request.args.get("category", type=int)
    
    # 获取分类列表
    db = get_db()
    categories = db.execute("SELECT * FROM product_category ORDER BY sort_order").fetchall()
    
    # 获取产品列表
    products = Product.get_list(category_id=category_id)
    
    return render_template(
        "main/product_list.html",
        company=company,
        products=products,
        categories=categories,
        current_category=category_id
    )


@bp.route("/products/<int:id>")
def product_detail(id):
    """产品详情"""
    company = CompanyInfo.get()
    product = Product.get_by_id(id)
    
    if product is None:
        flash("产品不存在。")
        return redirect(url_for("main.product_list"))
    
    # 获取相关产品
    db = get_db()
    related_products = db.execute(
        """SELECT id, name, cover_image, price FROM product 
           WHERE category_id = ? AND id != ? AND is_published = 1
           ORDER BY created DESC LIMIT 4""",
        (product["category_id"], id)
    ).fetchall()
    
    # 解析图片列表
    import json
    images = []
    if product["images"]:
        try:
            images = json.loads(product["images"])
        except:
            pass
    
    return render_template(
        "main/product_detail.html",
        company=company,
        product=product,
        related_products=related_products,
        images=images
    )


@bp.route("/services")
def service_list():
    """服务列表"""
    company = CompanyInfo.get()
    services = Service.get_list()
    return render_template(
        "main/service_list.html",
        company=company,
        services=services
    )


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    """联系我们"""
    company = CompanyInfo.get()
    page = Page.get_by_slug("contact")
    
    if request.method == "POST":
        data = {
            "name": request.form.get("name", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "email": request.form.get("email", "").strip(),
            "company": request.form.get("company", "").strip(),
            "content": request.form.get("content", "").strip()
        }
        
        # 验证
        if not data["name"]:
            flash("请输入您的姓名。", "error")
        elif not data["content"]:
            flash("请输入留言内容。", "error")
        elif not data["phone"] and not data["email"]:
            flash("请输入联系电话或邮箱。", "error")
        else:
            Message.create(data)
            flash("感谢您的留言，我们会尽快与您联系！", "success")
            return redirect(url_for("main.contact"))
    
    return render_template(
        "main/contact.html",
        company=company,
        page=page
    )


@bp.route("/page/<slug>")
def page(slug):
    """单页面"""
    company = CompanyInfo.get()
    page = Page.get_by_slug(slug)
    
    if page is None:
        flash("页面不存在。")
        return redirect(url_for("index"))
    
    return render_template("main/page.html", company=company, page=page)


@bp.context_processor
def inject_company():
    """向所有模板注入公司信息"""
    company = CompanyInfo.get()
    return dict(company=company)
