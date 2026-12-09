"""Application factory using the team's existing MySQL schema."""
import os
import secrets
from pathlib import Path
from flask import Flask, render_template
from flask_bootstrap import Bootstrap5
from flask_mysqldb import MySQL
from flask_wtf.csrf import CSRFProtect, CSRFError

mysql = MySQL()
csrf = CSRFProtect()

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    secret_path = Path(app.instance_path) / '.session-secret'
    if not os.environ.get('SECRET_KEY') and not secret_path.exists():
        try:
            with open(secret_path, 'x', opener=lambda p, f: os.open(p, f, 0o600)) as f:
                f.write(secrets.token_hex(32))
        except FileExistsError:
            pass
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY') or secret_path.read_text(),
        MYSQL_HOST=os.environ.get('MYSQL_HOST', 'localhost'),
        MYSQL_PORT=int(os.environ.get('MYSQL_PORT', '3306')),
        MYSQL_USER=os.environ.get('MYSQL_USER', 'root'),
        MYSQL_PASSWORD=os.environ.get('MYSQL_PASSWORD', ''),
        MYSQL_DB=os.environ.get('MYSQL_DB', 'library'),
        MYSQL_CURSORCLASS='DictCursor', MAX_CONTENT_LENGTH=5*1024*1024,
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', DEBUG=False)
    if test_config:
        app.config.update(test_config)
    mysql.init_app(app)
    csrf.init_app(app)
    Bootstrap5(app)
    from .views import bp
    app.register_blueprint(bp)

    @app.errorhandler(CSRFError)
    def invalid_csrf(error):
        return render_template('error.html', code=400, message='The form expired or could not be verified. Reload the page and try again.'), 400

    def error_page(error):
        code = getattr(error, 'code', 500)
        messages = {400:'Check the submitted information and try again.',
                    403:'Your account does not have permission to perform this action.',
                    404:'The page or item could not be found.',
                    409:'The record changed while you were working. Reload it before trying again.',
                    413:'The image is too large. Choose a file smaller than 5 MB.',
                    500:'We could not complete that action. Please try again later.'}
        if code == 500:
            try:
                mysql.connection.rollback()
            except Exception:
                pass
        return render_template('error.html', code=code, message=messages[code]), code
    for code in (400,403,404,409,413,500):
        app.register_error_handler(code, error_page)
    return app
