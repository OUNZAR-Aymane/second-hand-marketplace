from flask import Flask
from flask_cors import CORS
from .database.database import db, init_database
from flask_login import LoginManager
from .database.models import User
from .api.config import api_bp
from .web.config import web_bp
import os

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = '12345'
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(basedir, 'database', 'database.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app) 
with app.app_context():
    init_database()

app.register_blueprint(web_bp)
app.register_blueprint(api_bp)

login_manager = LoginManager()
login_manager.login_view = 'web.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == '__main__':
    app.run(debug=False)
