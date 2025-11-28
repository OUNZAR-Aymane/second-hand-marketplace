from .config import web_bp
from flask_login import login_user, login_required, current_user, logout_user
from flask import render_template
from ..database.database import db

@web_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html',  email=current_user.email)