import os

from flask import Flask


def nl2br(value):
    """Convert newlines to <br> tags."""
    if value is None:
        return ""
    return value.replace('\n', '<br>')


def create_app(test_config=None):
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "company_website.sqlite"),
    )

    app.jinja_env.filters['nl2br'] = nl2br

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
        return "Hello, World!"

    from . import db

    db.init_app(app)

    from . import auth
    from . import admin
    from . import main

    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp, url_prefix="/admin")
    app.register_blueprint(main.bp)

    app.add_url_rule("/", endpoint="index")

    return app
