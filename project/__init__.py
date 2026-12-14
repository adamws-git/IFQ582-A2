from flask import Flask
from flask_mysqldb import MySQL
from flask_bootstrap import Bootstrap5

mysql = MySQL()

def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "thetestenv"
    app.config["MYSQL_HOST"] = "localhost"
    app.config["MYSQL_USER"] = "admin"
    app.config["MYSQL_PASSWORD"] = "pword"
    app.config["MYSQL_DB"] = "library"
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)
    Bootstrap5(app)

    from . import views

    app.register_blueprint(views.bp)

    return app