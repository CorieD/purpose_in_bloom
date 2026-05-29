from flask import Flask, request
from flask_mail import Mail
import os
from dotenv import load_dotenv
import markupsafe
import flask as _flask
# Compatibility shim: Flask 3 removed `Markup` from `flask` package;
# some libraries (Flask-WTF <=1.1.x) still import `Markup` from `flask`.
if not hasattr(_flask, 'Markup'):
    _flask.Markup = markupsafe.Markup
import werkzeug
try:
    import werkzeug.urls as _werkzeug_urls
except Exception:
    _werkzeug_urls = None

# Compatibility shim: older Flask-WTF expects `url_encode` in werkzeug.urls
if _werkzeug_urls is not None and not hasattr(_werkzeug_urls, 'url_encode'):
    import urllib.parse

    def _url_encode(obj, charset='utf-8', sort=False, key=None):
        if hasattr(obj, 'items'):
            items = obj.items()
        else:
            items = obj
        return urllib.parse.urlencode(list(items), doseq=True)

    _werkzeug_urls.url_encode = _url_encode

from flask_wtf import CSRFProtect
import logging
from logging.handlers import RotatingFileHandler

# Load environment variables from .env file
load_dotenv()

mail = Mail()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-secret-key')
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

    # Cookie security defaults
    app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'True').lower() == 'true'
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = os.getenv('SESSION_COOKIE_SAMESITE', 'Lax')

    # Initialize extensions
    mail.init_app(app)
    csrf.init_app(app)

    # Ensure logs directory
    try:
        os.makedirs('logs', exist_ok=True)
    except Exception:
        pass

    # Basic file logging for production troubleshooting
    if not app.debug and not app.testing:
        handler = RotatingFileHandler('logs/app.log', maxBytes=1000000, backupCount=3)
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
        handler.setFormatter(formatter)
        app.logger.addHandler(handler)

    @app.after_request
    def set_security_headers(response):
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'no-referrer-when-downgrade'
        response.headers['Permissions-Policy'] = 'geolocation=()'
        response.headers['Content-Security-Policy'] = "default-src 'self' https:; script-src 'self' https: 'unsafe-inline'; style-src 'self' https: 'unsafe-inline'; img-src 'self' data: https:;"
        # Only set HSTS when request is secure
        try:
            if request.is_secure:
                response.headers['Strict-Transport-Security'] = 'max-age=63072000; includeSubDomains; preload'
        except Exception:
            pass
        return response

    from app.routes import main
    app.register_blueprint(main)

    return app


app = create_app()
