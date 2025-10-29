from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_mail import Mail

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ead0a8d80ad2d7e976009fabfa3bcd64'  # Replace with a real secret key
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:adarsh@localhost/smart_library_db'  # Replace with your PostgreSQL username and password if needed  # Replace with your PostgreSQL connection string
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'
bcrypt = Bcrypt(app)
mail = Mail(app)

app.config['MAIL_SERVER'] = 'smtp.googlemail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'  # Replace with your email
app.config['MAIL_PASSWORD'] = 'your_password'      # Replace with your password

from app import routes
