import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash

from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from flask import current_app

from .auth import login_required
from .db import (
    get_db, CompanyInfo, News, Product, Service, 
    Message, Banner, Page
)

bp = Blueprint("admin", __name__, url_prefix="/admin")


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file):
    """保存上传的文件"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 添加时间戳避免重名
        name, ext = os.path.splitext(filename)
        filename = f"{name}_{int(datetime.now().timestamp())}{ext}"
        filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        return f"uploads/{filename}"
    return None


@bp.before_request
@login_required
def before_request():
    """所有管理页面都需要登录"""
    pass


@bp.route("/")
def index():
    """后台首页"""
    db = get_db()
    
    # 统计数据
    stats = {
        "news_count": db.execute("SELECT COUNT(*) as count FROM news").fetchone()["count"],
        "product_count": db.execute("SELECT COUNT(*) as count FROM product").fetchone()["count"],
        "service_count": db.execute("SELECT COUNT(*) as count FROM service").fetchone()["count"],
        "message_count": db.execute("SELECT COUNT(*) as count FROM message WHERE is_read = 0").fetchone()["count"],
    }
    
    # 最新留言
    latest_messages = db.execute(
        "SELECT * FROM message ORDER BY created DESC LIMIT 5"
    ).fetchall()
    
    return render_template(
        "admin/index.html",
        stats=stats,
        latest_messages=latest_messages
    )


# ========== 公司信息管理 ==========

@bp.route("/company", methods=["GET", "POST"])
def company():
    """公司信息管理"""
    if request.method == "POST":
        data = {
            "name": request.form.get("name", "").strip(),
            "slogan": request.form.get("slogan", "").strip(),
            "description": request.form.get("description", "").strip(),
            "address": request.form.get("address", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "email": request.form.get("email", "").strip(),
            "icp": request.form.get("icp", "").strip(),
            "copyright": request.form.get("copyright", "").strip(),
        }
        
        # 处理logo上传
        if "logo" in request.files:
            file = request.files["logo"]
            if file.filename:
                filepath = save_uploaded_file(file)
                if filepath:
                    data["logo"] = filepath
        
        CompanyInfo.update(data)
        flash("公司信息更新成功。", "success")
        return redirect(url_for("admin.company"))
    
    company_info = CompanyInfo.get()
    return render_template("admin/company.html", company=company_info)


# ========== 新闻管理 ==========

@bp.route("/news")
def news_list():
    """新闻列表"""
    db = get_db()
    news_items = db.execute(
        """SELECT n.*, nc.name as category_name 
           FROM news n LEFT JOIN news_category nc ON n.category_id = nc.id
           ORDER BY n.created DESC"""
    ).fetchall()
    return render_template("admin/news_list.html", news_items=news_items)


@bp.route("/news/create", methods=["GET", "POST"])
def news_create():
    """创建新闻"""
    db = get_db()
    categories = db.execute("SELECT * FROM news_category ORDER BY sort_order").fetchall()
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category_id = request.form.get("category_id", type=int)
        summary = request.form.get("summary", "").strip()
        content = request.form.get("content", "").strip()
        author = request.form.get("author", "").strip()
        is_published = 1 if request.form.get("is_published") else 0
        
        if not title:
            flash("请输入新闻标题。", "error")
        elif not content:
            flash("请输入新闻内容。", "error")
        else:
            cover_image = None
            if "cover_image" in request.files:
                file = request.files["cover_image"]
                if file.filename:
                    cover_image = save_uploaded_file(file)
            
            db.execute(
                """INSERT INTO news (category_id, title, summary, content, cover_image, author, is_published)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (category_id, title, summary, content, cover_image, author, is_published)
            )
            db.commit()
            flash("新闻创建成功。", "success")
            return redirect(url_for("admin.news_list"))
    
    return render_template("admin/news_form.html", categories=categories, news=None)


@bp.route("/news/<int:id>/edit", methods=["GET", "POST"])
def news_edit(id):
    """编辑新闻"""
    db = get_db()
    news = News.find_by_id("news", id)
    categories = db.execute("SELECT * FROM news_category ORDER BY sort_order").fetchall()
    
    if news is None:
        flash("新闻不存在。", "error")
        return redirect(url_for("admin.news_list"))
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category_id = request.form.get("category_id", type=int)
        summary = request.form.get("summary", "").strip()
        content = request.form.get("content", "").strip()
        author = request.form.get("author", "").strip()
        is_published = 1 if request.form.get("is_published") else 0
        
        if not title:
            flash("请输入新闻标题。", "error")
        elif not content:
            flash("请输入新闻内容。", "error")
        else:
            cover_image = news["cover_image"]
            if "cover_image" in request.files:
                file = request.files["cover_image"]
                if file.filename:
                    new_image = save_uploaded_file(file)
                    if new_image:
                        cover_image = new_image
            
            db.execute(
                """UPDATE news SET category_id = ?, title = ?, summary = ?, content = ?,
                   cover_image = ?, author = ?, is_published = ?, updated = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (category_id, title, summary, content, cover_image, author, is_published, id)
            )
            db.commit()
            flash("新闻更新成功。", "success")
            return redirect(url_for("admin.news_list"))
    
    return render_template("admin/news_form.html", categories=categories, news=news)


@bp.route("/news/<int:id>/delete", methods=["POST"])
def news_delete(id):
    """删除新闻"""
    News.delete("news", id)
    flash("新闻删除成功。", "success")
    return redirect(url_for("admin.news_list"))


# ========== 产品管理 ==========

@bp.route("/products")
def product_list():
    """产品列表"""
    db = get_db()
    products = db.execute(
        """SELECT p.*, pc.name as category_name 
           FROM product p LEFT JOIN product_category pc ON p.category_id = pc.id
           ORDER BY p.sort_order ASC, p.created DESC"""
    ).fetchall()
    return render_template("admin/product_list.html", products=products)


@bp.route("/products/create", methods=["GET", "POST"])
def product_create():
    """创建产品"""
    db = get_db()
    categories = db.execute("SELECT * FROM product_category ORDER BY sort_order").fetchall()
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id", type=int)
        description = request.form.get("description", "").strip()
        content = request.form.get("content", "").strip()
        price = request.form.get("price", type=float)
        is_featured = 1 if request.form.get("is_featured") else 0
        is_published = 1 if request.form.get("is_published") else 0
        sort_order = request.form.get("sort_order", 0, type=int)
        
        if not name:
            flash("请输入产品名称。", "error")
        else:
            cover_image = None
            if "cover_image" in request.files:
                file = request.files["cover_image"]
                if file.filename:
                    cover_image = save_uploaded_file(file)
            
            db.execute(
                """INSERT INTO product (category_id, name, description, content, price, 
                   cover_image, is_featured, is_published, sort_order)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (category_id, name, description, content, price, cover_image, 
                 is_featured, is_published, sort_order)
            )
            db.commit()
            flash("产品创建成功。", "success")
            return redirect(url_for("admin.product_list"))
    
    return render_template("admin/product_form.html", categories=categories, product=None)


@bp.route("/products/<int:id>/edit", methods=["GET", "POST"])
def product_edit(id):
    """编辑产品"""
    db = get_db()
    product = Product.find_by_id("product", id)
    categories = db.execute("SELECT * FROM product_category ORDER BY sort_order").fetchall()
    
    if product is None:
        flash("产品不存在。", "error")
        return redirect(url_for("admin.product_list"))
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id", type=int)
        description = request.form.get("description", "").strip()
        content = request.form.get("content", "").strip()
        price = request.form.get("price", type=float)
        is_featured = 1 if request.form.get("is_featured") else 0
        is_published = 1 if request.form.get("is_published") else 0
        sort_order = request.form.get("sort_order", 0, type=int)
        
        if not name:
            flash("请输入产品名称。", "error")
        else:
            cover_image = product["cover_image"]
            if "cover_image" in request.files:
                file = request.files["cover_image"]
                if file.filename:
                    new_image = save_uploaded_file(file)
                    if new_image:
                        cover_image = new_image
            
            db.execute(
                """UPDATE product SET category_id = ?, name = ?, description = ?, content = ?,
                   price = ?, cover_image = ?, is_featured = ?, is_published = ?, 
                   sort_order = ?, updated = CURRENT_TIMESTAMP WHERE id = ?""",
                (category_id, name, description, content, price, cover_image, 
                 is_featured, is_published, sort_order, id)
            )
            db.commit()
            flash("产品更新成功。", "success")
            return redirect(url_for("admin.product_list"))
    
    return render_template("admin/product_form.html", categories=categories, product=product)


@bp.route("/products/<int:id>/delete", methods=["POST"])
def product_delete(id):
    """删除产品"""
    Product.delete("product", id)
    flash("产品删除成功。", "success")
    return redirect(url_for("admin.product_list"))


# ========== 服务管理 ==========

@bp.route("/services")
def service_list():
    """服务列表"""
    services = Service.find_all("service", order_by="sort_order ASC")
    return render_template("admin/service_list.html", services=services)


@bp.route("/services/create", methods=["GET", "POST"])
def service_create():
    """创建服务"""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        icon = request.form.get("icon", "").strip()
        summary = request.form.get("summary", "").strip()
        content = request.form.get("content", "").strip()
        sort_order = request.form.get("sort_order", 0, type=int)
        is_published = 1 if request.form.get("is_published") else 0
        
        if not name:
            flash("请输入服务名称。", "error")
        elif not content:
            flash("请输入服务内容。", "error")
        else:
            db = get_db()
            db.execute(
                """INSERT INTO service (name, icon, summary, content, sort_order, is_published)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (name, icon, summary, content, sort_order, is_published)
            )
            db.commit()
            flash("服务创建成功。", "success")
            return redirect(url_for("admin.service_list"))
    
    return render_template("admin/service_form.html", service=None)


@bp.route("/services/<int:id>/edit", methods=["GET", "POST"])
def service_edit(id):
    """编辑服务"""
    db = get_db()
    service = Service.find_by_id("service", id)
    
    if service is None:
        flash("服务不存在。", "error")
        return redirect(url_for("admin.service_list"))
    
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        icon = request.form.get("icon", "").strip()
        summary = request.form.get("summary", "").strip()
        content = request.form.get("content", "").strip()
        sort_order = request.form.get("sort_order", 0, type=int)
        is_published = 1 if request.form.get("is_published") else 0
        
        if not name:
            flash("请输入服务名称。", "error")
        elif not content:
            flash("请输入服务内容。", "error")
        else:
            db.execute(
                """UPDATE service SET name = ?, icon = ?, summary = ?, content = ?,
                   sort_order = ?, is_published = ? WHERE id = ?""",
                (name, icon, summary, content, sort_order, is_published, id)
            )
            db.commit()
            flash("服务更新成功。", "success")
            return redirect(url_for("admin.service_list"))
    
    return render_template("admin/service_form.html", service=service)


@bp.route("/services/<int:id>/delete", methods=["POST"])
def service_delete(id):
    """删除服务"""
    Service.delete("service", id)
    flash("服务删除成功。", "success")
    return redirect(url_for("admin.service_list"))


# ========== 留言管理 ==========

@bp.route("/messages")
def message_list():
    """留言列表"""
    db = get_db()
    messages = db.execute(
        "SELECT * FROM message ORDER BY created DESC"
    ).fetchall()
    return render_template("admin/message_list.html", messages=messages)


@bp.route("/messages/<int:id>/reply", methods=["POST"])
def message_reply(id):
    """回复留言"""
    reply_content = request.form.get("reply", "").strip()
    
    if not reply_content:
        flash("请输入回复内容。", "error")
    else:
        Message.reply(id, reply_content)
        flash("回复成功。", "success")
    
    return redirect(url_for("admin.message_list"))


@bp.route("/messages/<int:id>/delete", methods=["POST"])
def message_delete(id):
    """删除留言"""
    Message.delete("message", id)
    flash("留言删除成功。", "success")
    return redirect(url_for("admin.message_list"))


# ========== 轮播图管理 ==========

@bp.route("/banners")
def banner_list():
    """轮播图列表"""
    banners = Banner.find_all("banner", order_by="sort_order ASC")
    return render_template("admin/banner_list.html", banners=banners)


@bp.route("/banners/create", methods=["GET", "POST"])
def banner_create():
    """创建轮播图"""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subtitle = request.form.get("subtitle", "").strip()
        link = request.form.get("link", "").strip()
        sort_order = request.form.get("sort_order", 0, type=int)
        is_published = 1 if request.form.get("is_published") else 0
        
        image = None
        if "image" in request.files:
            file = request.files["image"]
            if file.filename:
                image = save_uploaded_file(file)
        
        if not image:
            flash("请上传轮播图。", "error")
        else:
            db = get_db()
            db.execute(
                """INSERT INTO banner (title, subtitle, image, link, sort_order, is_published)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (title, subtitle, image, link, sort_order, is_published)
            )
            db.commit()
            flash("轮播图创建成功。", "success")
            return redirect(url_for("admin.banner_list"))
    
    return render_template("admin/banner_form.html", banner=None)


@bp.route("/banners/<int:id>/edit", methods=["GET", "POST"])
def banner_edit(id):
    """编辑轮播图"""
    db = get_db()
    banner = Banner.find_by_id("banner", id)
    
    if banner is None:
        flash("轮播图不存在。", "error")
        return redirect(url_for("admin.banner_list"))
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subtitle = request.form.get("subtitle", "").strip()
        link = request.form.get("link", "").strip()
        sort_order = request.form.get("sort_order", 0, type=int)
        is_published = 1 if request.form.get("is_published") else 0
        
        image = banner["image"]
        if "image" in request.files:
            file = request.files["image"]
            if file.filename:
                new_image = save_uploaded_file(file)
                if new_image:
                    image = new_image
        
        db.execute(
            """UPDATE banner SET title = ?, subtitle = ?, image = ?, link = ?,
               sort_order = ?, is_published = ? WHERE id = ?""",
            (title, subtitle, image, link, sort_order, is_published, id)
        )
        db.commit()
        flash("轮播图更新成功。", "success")
        return redirect(url_for("admin.banner_list"))
    
    return render_template("admin/banner_form.html", banner=banner)


@bp.route("/banners/<int:id>/delete", methods=["POST"])
def banner_delete(id):
    """删除轮播图"""
    Banner.delete("banner", id)
    flash("轮播图删除成功。", "success")
    return redirect(url_for("admin.banner_list"))


# ========== 页面管理 ==========

@bp.route("/pages")
def page_list():
    """页面列表"""
    pages = Page.find_all("page")
    return render_template("admin/page_list.html", pages=pages)


@bp.route("/pages/<int:id>/edit", methods=["GET", "POST"])
def page_edit(id):
    """编辑页面"""
    db = get_db()
    page = Page.find_by_id("page", id)
    
    if page is None:
        flash("页面不存在。", "error")
        return redirect(url_for("admin.page_list"))
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        is_published = 1 if request.form.get("is_published") else 0
        
        if not title:
            flash("请输入页面标题。", "error")
        elif not content:
            flash("请输入页面内容。", "error")
        else:
            db.execute(
                """UPDATE page SET title = ?, content = ?, is_published = ?,
                   updated = CURRENT_TIMESTAMP WHERE id = ?""",
                (title, content, is_published, id)
            )
            db.commit()
            flash("页面更新成功。", "success")
            return redirect(url_for("admin.page_list"))
    
    return render_template("admin/page_form.html", page=page)
