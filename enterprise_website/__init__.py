import os

from flask import Flask
from . import db


def create_app(test_config=None):
    """创建和配置 Flask 应用实例"""
    app = Flask(__name__, instance_relative_config=True)
    
    # 默认配置
    app.config.from_mapping(
        SECRET_KEY="dev-secret-key-change-in-production",
        DATABASE=os.path.join(app.instance_path, "enterprise.sqlite"),
        UPLOAD_FOLDER=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads"),
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,  # 16MB 文件上传限制
    )

    if test_config is None:
        # 加载实例配置（如果存在）
        app.config.from_pyfile("config.py", silent=True)
    else:
        # 加载测试配置
        app.config.update(test_config)

    # 确保实例文件夹存在
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass
    
    # 确保上传文件夹存在
    try:
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    except OSError:
        pass

    # 注册数据库
    db.init_app(app)

    # 注册蓝图
    from .blueprints import auth, front, admin
    app.register_blueprint(auth.bp)
    app.register_blueprint(front.bp)
    app.register_blueprint(admin.bp)

    # 添加根路由规则
    app.add_url_rule("/", endpoint="index")

    # 注册模板全局变量
    @app.context_processor
    def inject_site_config():
        from .db import SiteConfig
        config = SiteConfig.get()
        return dict(site_config=config)

    return app
