from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_database():
    #db.drop_all()  # Drop all tables first (for testing)
    db.create_all()  # Then recreate them


