from .config import web_bp
from flask_login import login_user, login_required, current_user, logout_user
from flask import redirect, render_template, url_for
from ..database.database import db

@web_bp.route('/profile')
@login_required
def profile():
    if current_user.is_authenticated:
        return render_template('profile.html',  email=current_user.email)
    else:
        return redirect(url_for('web.login'))
    
@web_bp.route('/new_listing')
@login_required
def create_listing():
    return render_template('new_listing.html')