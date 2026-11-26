from flask import Flask
from db import db
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
import os
import secrets
from jinja2 import FileSystemLoader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.jinja_loader = FileSystemLoader(os.path.join(BASE_DIR, '..', 'frontend'))

app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)

lm = LoginManager(app)
lm.login_view = 'login'
lm.login_message = 'Faça login para acessar esta página.'

app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///dados.db"
db.init_app(app)

csrf = CSRFProtect(app)
