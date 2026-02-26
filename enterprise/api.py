from flask import Blueprint, jsonify, request
from .db import News, Product, Service, Message

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/news")
def api_news():
    """API: 获取新闻列表"""
    category_id = request.args.get("category", type=int)
    limit = request.args.get("limit", type=int)
    news_items = News.get_list(category_id=category_id, limit=limit)
    return jsonify([dict(row) for row in news_items])


@bp.route("/news/<int:id>")
def api_news_detail(id):
    """API: 获取新闻详情"""
    news = News.get_by_id(id)
    if news is None:
        return jsonify({"error": "News not found"}), 404
    return jsonify(dict(news))


@bp.route("/products")
def api_products():
    """API: 获取产品列表"""
    category_id = request.args.get("category", type=int)
    featured_only = request.args.get("featured", type=bool)
    limit = request.args.get("limit", type=int)
    products = Product.get_list(
        category_id=category_id, 
        featured_only=featured_only, 
        limit=limit
    )
    return jsonify([dict(row) for row in products])


@bp.route("/products/<int:id>")
def api_product_detail(id):
    """API: 获取产品详情"""
    product = Product.get_by_id(id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(dict(product))


@bp.route("/services")
def api_services():
    """API: 获取服务列表"""
    limit = request.args.get("limit", type=int)
    services = Service.get_list(limit=limit)
    return jsonify([dict(row) for row in services])


@bp.route("/message", methods=["POST"])
def api_message():
    """API: 提交留言"""
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    if not data.get("name"):
        return jsonify({"error": "Name is required"}), 400
    
    if not data.get("content"):
        return jsonify({"error": "Content is required"}), 400
    
    try:
        Message.create(data)
        return jsonify({"message": "Message sent successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
