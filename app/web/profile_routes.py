from .config import web_bp
from flask_login import login_user, login_required, current_user, logout_user
from flask import redirect, render_template, url_for
from ..database.database import db

@web_bp.route('/profile')
@login_required
def profile():
    if current_user.is_authenticated:
        listings = current_user.listings
        credits = current_user.credits
        listings_data = [listing.to_dict() for listing in listings]
        credits_data = [credit.to_dict() for credit in credits]
        return render_template('profile.html',  email=current_user.email, id=current_user.id, listings=listings_data, credits=credits_data)
    else:
        return redirect(url_for('web.login'))
    