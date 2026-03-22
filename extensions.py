"""
Extension instances for the application.
"""
from flask_sqlalchemy import SQLAlchemy

from flask_login import LoginManager

# Initialize SQLAlchemy
db = SQLAlchemy()
# Initialize LoginManager
login_manager = LoginManager()
