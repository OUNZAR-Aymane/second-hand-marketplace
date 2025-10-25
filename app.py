from flask import Flask, jsonify, make_response
from web.routes import web_bp
from api.routes import api_bp
from database.database import db, init_database
from flask_login import LoginManager
from database.models import *
app = Flask(__name__)
app.config['SECRET_KEY'] = '12345'
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///../database/database.db"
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