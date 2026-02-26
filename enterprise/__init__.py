import os
from flask import Flask


def create_app(test_config=None):
    """创建并配置Flask企业网站应用实例"""
    app = Flask(__name__, instance_relative_config=True)
    
    # 设置上传文件夹为 static/uploads
    upload_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    
    app.config.from_mapping(
        SECRET_KEY="enterprise-secret-key-change-in-production",
        DATABASE=os.path.join(app.instance_path, "enterprise.sqlite"),
        UPLOAD_FOLDER=upload_folder,
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,  # 16MB最大上传限制
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)

    # 确保实例文件夹和上传文件夹存在
    try:
        os.makedirs(app.instance_path, exist_ok=True)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    except OSError:
        pass

    # 注册数据库命令
    from . import db
    db.init_app(app)

    # 注册蓝图
    from . import auth
    from . import main
    from . import admin
    from . import api

    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(api.bp)

    # 设置根路由
    app.add_url_rule("/", endpoint="index")

    return app
