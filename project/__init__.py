from flask import Flask, render_template
from flask_mysqldb import MySQL
from flask_bootstrap import Bootstrap5

mysql = MySQL()

def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "thetestenv"
    app.config["MYSQL_HOST"] = "localhost"
    app.config["MYSQL_USER"] = "admin"
    app.config["MYSQL_PASSWORD"] = "password"
    app.config["MYSQL_DB"] = "library"
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)
    Bootstrap5(app)

    from . import views

    app.register_blueprint(views.bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, title="Page not found",
                               message="The page or collection you requested could not be found."), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("error.html", code=500, title="Something went wrong",
                               message="Please try again later."), 500
    
    @app.errorhandler(403)
    def internal_error(e):
        return render_template("error.html", code=403, title="This item is restricted. Please log in and request access if required.",
                               message="Please try again later."), 403

    return app
