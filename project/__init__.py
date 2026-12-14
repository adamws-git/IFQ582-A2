import os
import secrets
from flask import Flask, render_template
from flask_mysqldb import MySQL
from flask_bootstrap import Bootstrap5

mysql = MySQL()

def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MYSQL_HOST"] = os.environ.get("MYSQL_HOST", "localhost")
    app.config["MYSQL_USER"] = os.environ.get("MYSQL_USER", "root")
    app.config["MYSQL_PASSWORD"] = os.environ.get("MYSQL_PASSWORD", "")
    app.config["MYSQL_DB"] = os.environ.get("MYSQL_DB", "library")
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    app.config["MYSQL_PORT"] = int(os.environ.get("MYSQL_PORT", "3306"))

    mysql.init_app(app)
    Bootstrap5(app)

    from . import views

    app.register_blueprint(views.bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("500.html"), 500

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("collection-error.html", code=403, message="Your account does not have permission to perform this action."), 403

    return app
