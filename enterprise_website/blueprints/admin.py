import os
import uuid
from datetime import datetime

from flask import Blueprint
from flask import current_app
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from ..db import (
    Admin, Banner, Product, ProductCategory, News, NewsCategory,
    Message, SiteConfig, Page, get_db
)
from .auth import admin_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


def allowed_file(filename):
    """检查文件类型是否允许"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file):
    """保存上传的文件"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 添加 UUID 前缀避免重名
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        return unique_filename
    return None


@bp.route("/")
@admin_required
def dashboard():
    """后台首页"""
    db = get_db()
    
    # 统计数据
    stats = {
        'product_count': db.execute("SELECT COUNT(*) as count FROM product").fetchone()['count'],
        'news_count': db.execute("SELECT COUNT(*) as count FROM news").fetchone()['count'],
        'message_count': db.execute("SELECT COUNT(*) as count FROM message").fetchone()['count'],
        'unread_message_count': db.execute(
            "SELECT COUNT(*) as count FROM message WHERE is_read = 0"
        ).fetchone()['count'],
    }
    
    # 最新留言
    recent_messages = Message.get_all()[:5]
    
    return render_template("admin/dashboard.html", 
                         stats=stats, 
                         messages=recent_messages)


# ==================== 轮播图管理 ====================

@bp.route("/banners")
@admin_required
def banners():
    """轮播图列表"""
    banners = Banner.get_all()
    return render_template("admin/banners.html", banners=banners)


@bp.route("/banners/create", methods=("GET", "POST"))
@admin_required
def banner_create():
    """添加轮播图"""
    if request.method == "POST":
        title = request.form["title"]
        link = request.form.get("link", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        is_active = 1 if request.form.get("is_active") else 0
        
        error = None
        if not title:
            error = "请输入标题"
        
        # 处理文件上传
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                image = save_uploaded_file(file)
                if not image:
                    error = "请上传有效的图片文件"
        
        if not image:
            error = "请上传图片"
        
        if error is None:
            db = get_db()
            db.execute(
                """INSERT INTO banner (title, image, link, sort_order, is_active) 
                   VALUES (?, ?, ?, ?, ?)""",
                (title, image, link, sort_order, is_active)
            )
            db.commit()
            flash("轮播图添加成功")
            return redirect(url_for("admin.banners"))
        
        flash(error)
    
    return render_template("admin/banner_form.html")


@bp.route("/banners/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def banner_edit(id):
    """编辑轮播图"""
    banner = Banner.fetchone("SELECT * FROM banner WHERE id = ?", (id,))
    if banner is None:
        flash("轮播图不存在")
        return redirect(url_for("admin.banners"))
    
    if request.method == "POST":
        title = request.form["title"]
        link = request.form.get("link", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        is_active = 1 if request.form.get("is_active") else 0
        
        error = None
        if not title:
            error = "请输入标题"
        
        image = banner["image"]
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                new_image = save_uploaded_file(file)
                if new_image:
                    image = new_image
                else:
                    error = "请上传有效的图片文件"
        
        if error is None:
            db = get_db()
            db.execute(
                """UPDATE banner SET title = ?, image = ?, link = ?, 
                   sort_order = ?, is_active = ? WHERE id = ?""",
                (title, image, link, sort_order, is_active, id)
            )
            db.commit()
            flash("轮播图更新成功")
            return redirect(url_for("admin.banners"))
        
        flash(error)
    
    return render_template("admin/banner_form.html", banner=banner)


@bp.route("/banners/<int:id>/delete")
@admin_required
def banner_delete(id):
    """删除轮播图"""
    db = get_db()
    db.execute("DELETE FROM banner WHERE id = ?", (id,))
    db.commit()
    flash("轮播图删除成功")
    return redirect(url_for("admin.banners"))


# ==================== 产品管理 ====================

@bp.route("/products")
@admin_required
def admin_products():
    """产品列表"""
    db = get_db()
    products = db.execute(
        """SELECT p.*, c.name as category_name 
           FROM product p 
           JOIN product_category c ON p.category_id = c.id 
           ORDER BY p.created_at DESC"""
    ).fetchall()
    return render_template("admin/products.html", products=products)


@bp.route("/products/create", methods=("GET", "POST"))
@admin_required
def product_create():
    """添加产品"""
    categories = ProductCategory.get_all()
    
    if request.method == "POST":
        category_id = request.form.get("category_id", type=int)
        title = request.form["title"]
        summary = request.form.get("summary", "")
        content = request.form.get("content", "")
        price = request.form.get("price", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        is_active = 1 if request.form.get("is_active") else 0
        
        error = None
        if not title:
            error = "请输入产品名称"
        if not category_id:
            error = "请选择产品分类"
        
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                image = save_uploaded_file(file)
        
        if error is None:
            db = get_db()
            db.execute(
                """INSERT INTO product (category_id, title, summary, content, 
                   image, price, sort_order, is_active) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (category_id, title, summary, content, image, price, sort_order, is_active)
            )
            db.commit()
            flash("产品添加成功")
            return redirect(url_for("admin.admin_products"))
        
        flash(error)
    
    return render_template("admin/product_form.html", categories=categories)


@bp.route("/products/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def product_edit(id):
    """编辑产品"""
    product = Product.get_by_id(id)
    if product is None:
        flash("产品不存在")
        return redirect(url_for("admin.admin_products"))
    
    categories = ProductCategory.get_all()
    
    if request.method == "POST":
        category_id = request.form.get("category_id", type=int)
        title = request.form["title"]
        summary = request.form.get("summary", "")
        content = request.form.get("content", "")
        price = request.form.get("price", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        is_active = 1 if request.form.get("is_active") else 0
        
        error = None
        if not title:
            error = "请输入产品名称"
        if not category_id:
            error = "请选择产品分类"
        
        image = product["image"]
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                new_image = save_uploaded_file(file)
                if new_image:
                    image = new_image
        
        if error is None:
            db = get_db()
            db.execute(
                """UPDATE product SET category_id = ?, title = ?, summary = ?, 
                   content = ?, image = ?, price = ?, sort_order = ?, is_active = ? 
                   WHERE id = ?""",
                (category_id, title, summary, content, image, price, sort_order, is_active, id)
            )
            db.commit()
            flash("产品更新成功")
            return redirect(url_for("admin.admin_products"))
        
        flash(error)
    
    return render_template("admin/product_form.html", product=product, categories=categories)


@bp.route("/products/<int:id>/delete")
@admin_required
def product_delete(id):
    """删除产品"""
    db = get_db()
    db.execute("DELETE FROM product WHERE id = ?", (id,))
    db.commit()
    flash("产品删除成功")
    return redirect(url_for("admin.admin_products"))


# ==================== 产品分类管理 ====================

@bp.route("/product-categories")
@admin_required
def product_categories():
    """产品分类列表"""
    categories = ProductCategory.get_all()
    return render_template("admin/product_categories.html", categories=categories)


@bp.route("/product-categories/create", methods=("GET", "POST"))
@admin_required
def product_category_create():
    """添加产品分类"""
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        
        if not name:
            flash("请输入分类名称")
        else:
            db = get_db()
            db.execute(
                "INSERT INTO product_category (name, description, sort_order) VALUES (?, ?, ?)",
                (name, description, sort_order)
            )
            db.commit()
            flash("分类添加成功")
            return redirect(url_for("admin.product_categories"))
    
    return render_template("admin/product_category_form.html")


@bp.route("/product-categories/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def product_category_edit(id):
    """编辑产品分类"""
    category = ProductCategory.fetchone(
        "SELECT * FROM product_category WHERE id = ?", (id,)
    )
    if category is None:
        flash("分类不存在")
        return redirect(url_for("admin.product_categories"))
    
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        
        if not name:
            flash("请输入分类名称")
        else:
            db = get_db()
            db.execute(
                "UPDATE product_category SET name = ?, description = ?, sort_order = ? WHERE id = ?",
                (name, description, sort_order, id)
            )
            db.commit()
            flash("分类更新成功")
            return redirect(url_for("admin.product_categories"))
    
    return render_template("admin/product_category_form.html", category=category)


@bp.route("/product-categories/<int:id>/delete")
@admin_required
def product_category_delete(id):
    """删除产品分类"""
    db = get_db()
    db.execute("DELETE FROM product_category WHERE id = ?", (id,))
    db.commit()
    flash("分类删除成功")
    return redirect(url_for("admin.product_categories"))


# ==================== 新闻管理 ====================

@bp.route("/news")
@admin_required
def admin_news():
    """新闻列表"""
    db = get_db()
    news = db.execute(
        """SELECT n.*, c.name as category_name 
           FROM news n 
           JOIN news_category c ON n.category_id = c.id 
           ORDER BY n.created_at DESC"""
    ).fetchall()
    return render_template("admin/news.html", news=news)


@bp.route("/news/create", methods=("GET", "POST"))
@admin_required
def news_create():
    """添加新闻"""
    categories = NewsCategory.get_all()
    
    if request.method == "POST":
        category_id = request.form.get("category_id", type=int)
        title = request.form["title"]
        summary = request.form.get("summary", "")
        content = request.form.get("content", "")
        author = request.form.get("author", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        is_active = 1 if request.form.get("is_active") else 0
        
        error = None
        if not title:
            error = "请输入新闻标题"
        if not category_id:
            error = "请选择新闻分类"
        
        image = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                image = save_uploaded_file(file)
        
        if error is None:
            db = get_db()
            db.execute(
                """INSERT INTO news (category_id, title, summary, content, 
                   image, author, sort_order, is_active) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (category_id, title, summary, content, image, author, sort_order, is_active)
            )
            db.commit()
            flash("新闻添加成功")
            return redirect(url_for("admin.admin_news"))
        
        flash(error)
    
    return render_template("admin/news_form.html", categories=categories)


@bp.route("/news/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def news_edit(id):
    """编辑新闻"""
    news = News.get_by_id(id)
    if news is None:
        flash("新闻不存在")
        return redirect(url_for("admin.admin_news"))
    
    categories = NewsCategory.get_all()
    
    if request.method == "POST":
        category_id = request.form.get("category_id", type=int)
        title = request.form["title"]
        summary = request.form.get("summary", "")
        content = request.form.get("content", "")
        author = request.form.get("author", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        is_active = 1 if request.form.get("is_active") else 0
        
        error = None
        if not title:
            error = "请输入新闻标题"
        if not category_id:
            error = "请选择新闻分类"
        
        image = news["image"]
        if 'image' in request.files:
            file = request.files['image']
            if file.filename:
                new_image = save_uploaded_file(file)
                if new_image:
                    image = new_image
        
        if error is None:
            db = get_db()
            db.execute(
                """UPDATE news SET category_id = ?, title = ?, summary = ?, 
                   content = ?, image = ?, author = ?, sort_order = ?, is_active = ? 
                   WHERE id = ?""",
                (category_id, title, summary, content, image, author, sort_order, is_active, id)
            )
            db.commit()
            flash("新闻更新成功")
            return redirect(url_for("admin.admin_news"))
        
        flash(error)
    
    return render_template("admin/news_form.html", news=news, categories=categories)


@bp.route("/news/<int:id>/delete")
@admin_required
def news_delete(id):
    """删除新闻"""
    db = get_db()
    db.execute("DELETE FROM news WHERE id = ?", (id,))
    db.commit()
    flash("新闻删除成功")
    return redirect(url_for("admin.admin_news"))


# ==================== 新闻分类管理 ====================

@bp.route("/news-categories")
@admin_required
def news_categories():
    """新闻分类列表"""
    categories = NewsCategory.get_all()
    return render_template("admin/news_categories.html", categories=categories)


@bp.route("/news-categories/create", methods=("GET", "POST"))
@admin_required
def news_category_create():
    """添加新闻分类"""
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        
        if not name:
            flash("请输入分类名称")
        else:
            db = get_db()
            db.execute(
                "INSERT INTO news_category (name, description, sort_order) VALUES (?, ?, ?)",
                (name, description, sort_order)
            )
            db.commit()
            flash("分类添加成功")
            return redirect(url_for("admin.news_categories"))
    
    return render_template("admin/news_category_form.html")


@bp.route("/news-categories/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def news_category_edit(id):
    """编辑新闻分类"""
    category = NewsCategory.fetchone(
        "SELECT * FROM news_category WHERE id = ?", (id,)
    )
    if category is None:
        flash("分类不存在")
        return redirect(url_for("admin.news_categories"))
    
    if request.method == "POST":
        name = request.form["name"]
        description = request.form.get("description", "")
        sort_order = request.form.get("sort_order", 0, type=int)
        
        if not name:
            flash("请输入分类名称")
        else:
            db = get_db()
            db.execute(
                "UPDATE news_category SET name = ?, description = ?, sort_order = ? WHERE id = ?",
                (name, description, sort_order, id)
            )
            db.commit()
            flash("分类更新成功")
            return redirect(url_for("admin.news_categories"))
    
    return render_template("admin/news_category_form.html", category=category)


@bp.route("/news-categories/<int:id>/delete")
@admin_required
def news_category_delete(id):
    """删除新闻分类"""
    db = get_db()
    db.execute("DELETE FROM news_category WHERE id = ?", (id,))
    db.commit()
    flash("分类删除成功")
    return redirect(url_for("admin.news_categories"))


# ==================== 留言管理 ====================

@bp.route("/messages")
@admin_required
def messages():
    """留言列表"""
    messages = Message.get_all()
    return render_template("admin/messages.html", messages=messages)


@bp.route("/messages/<int:id>")
@admin_required
def message_view(id):
    """查看留言"""
    message = Message.fetchone("SELECT * FROM message WHERE id = ?", (id,))
    if message is None:
        flash("留言不存在")
        return redirect(url_for("admin.messages"))
    
    # 标记为已读
    db = get_db()
    db.execute("UPDATE message SET is_read = 1 WHERE id = ?", (id,))
    db.commit()
    
    return render_template("admin/message_view.html", message=message)


@bp.route("/messages/<int:id>/delete")
@admin_required
def message_delete(id):
    """删除留言"""
    db = get_db()
    db.execute("DELETE FROM message WHERE id = ?", (id,))
    db.commit()
    flash("留言删除成功")
    return redirect(url_for("admin.messages"))


# ==================== 网站配置 ====================

@bp.route("/settings", methods=("GET", "POST"))
@admin_required
def settings():
    """网站设置"""
    config = SiteConfig.get()
    
    if request.method == "POST":
        site_name = request.form["site_name"]
        site_title = request.form.get("site_title", "")
        site_keywords = request.form.get("site_keywords", "")
        site_description = request.form.get("site_description", "")
        company_name = request.form.get("company_name", "")
        company_address = request.form.get("company_address", "")
        company_phone = request.form.get("company_phone", "")
        company_email = request.form.get("company_email", "")
        icp = request.form.get("icp", "")
        
        db = get_db()
        db.execute(
            """UPDATE site_config SET 
               site_name = ?, site_title = ?, site_keywords = ?, site_description = ?,
               company_name = ?, company_address = ?, company_phone = ?, 
               company_email = ?, icp = ?, updated_at = ? WHERE id = 1""",
            (site_name, site_title, site_keywords, site_description,
             company_name, company_address, company_phone, 
             company_email, icp, datetime.now())
        )
        db.commit()
        flash("网站设置更新成功")
        return redirect(url_for("admin.settings"))
    
    return render_template("admin/settings.html", config=config)


# ==================== 页面管理 ====================

@bp.route("/pages")
@admin_required
def pages():
    """页面列表"""
    pages = Page.fetchall("SELECT * FROM page ORDER BY slug")
    return render_template("admin/pages.html", pages=pages)


@bp.route("/pages/<int:id>/edit", methods=("GET", "POST"))
@admin_required
def page_edit(id):
    """编辑页面"""
    page = Page.fetchone("SELECT * FROM page WHERE id = ?", (id,))
    if page is None:
        flash("页面不存在")
        return redirect(url_for("admin.pages"))
    
    if request.method == "POST":
        title = request.form["title"]
        content = request.form.get("content", "")
        is_active = 1 if request.form.get("is_active") else 0
        
        if not title:
            flash("请输入页面标题")
        else:
            db = get_db()
            db.execute(
                "UPDATE page SET title = ?, content = ?, is_active = ?, updated_at = ? WHERE id = ?",
                (title, content, is_active, datetime.now(), id)
            )
            db.commit()
            flash("页面更新成功")
            return redirect(url_for("admin.pages"))
    
    return render_template("admin/page_form.html", page=page)
