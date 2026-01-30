import os

from flask import Flask


def create_app(test_config=None):
    """创建和配置Flask应用实例"""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "company.sqlite"),
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)

    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    @app.route("/hello")
    def hello():
        return "欢迎来到企业网站系统!"

    # 注册数据库命令
    from . import db
    db.init_app(app)

    # 注册蓝图
    from . import main
    from . import admin
    from . import auth
    
    app.register_blueprint(main.bp)
    app.register_blueprint(admin.bp, url_prefix='/admin')
    app.register_blueprint(auth.bp)

    # 设置首页
    app.add_url_rule("/", endpoint="index")

    return app