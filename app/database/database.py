from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

db = SQLAlchemy()

def init_database():
    #db.drop_all()  # Drop all tables first (for testing)
    db.create_all()  # Then recreate them
