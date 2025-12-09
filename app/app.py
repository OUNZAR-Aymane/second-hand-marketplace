from flask import Flask, render_template
from flask_cors import CORS
from .database.database import db, init_database
from flask_login import LoginManager
from .database.models import BuyerProtectionConfig, User
from .api.config import api_bp
from .web.config import web_bp
from werkzeug.security import generate_password_hash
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
    admin = User.query.filter_by(email="admin@imt.test").first()
    cfg = BuyerProtectionConfig.query.first()
    #Admin user creation
    if not admin:
        admin_user = User(email="admin@imt.test", credits_cents=5000, password=generate_password_hash("adminpass"))
        db.session.add(admin_user)
    # Setting up Buyer Protection Config
    if not cfg:
        cfg = BuyerProtectionConfig(ratio_percent=0.05, bias_cents=30)
        db.session.add(cfg)
    if not admin or not cfg:
        db.session.commit()

app.register_blueprint(web_bp)
app.register_blueprint(api_bp)

@app.errorhandler(404)
def page_not_found(e):
    return render_template("errors/404.html"), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template("errors/403.html"), 403
@app.errorhandler(500)
def server_error(e):
    return render_template("errors/500.html"), 500

login_manager = LoginManager()
login_manager.login_view = 'web.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    user = User.query.filter_by(id=int(user_id)).first()
    if user and user.is_deleted:
        return None
    return user

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
