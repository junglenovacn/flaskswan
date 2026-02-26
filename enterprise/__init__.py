import os

from flask import Flask
from flask import render_template


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "enterprise.sqlite"),
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)

    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    from . import db
    db.init_app(app)

    from . import admin
    from . import home
    from . import products
    from . import news
    from . import contact
    from . import about

    app.register_blueprint(admin.bp)
    app.register_blueprint(home.bp)
    app.register_blueprint(products.bp)
    app.register_blueprint(news.bp)
    app.register_blueprint(contact.bp)
    app.register_blueprint(about.bp)

    app.add_url_rule("/", endpoint="home.index")

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("500.html"), 500

    return app
