from app.database.models import ListingStatus
from .config import web_bp
from flask_login import login_required, current_user
from flask import redirect, render_template, url_for
from ..database.database import db

@web_bp.route('/profile')
@login_required
def profile():
    if current_user.is_authenticated:
        active_listings = [listing for listing in current_user.listings if listing.status == ListingStatus.ACTIVE]
        credits = current_user.credits
        listings_data = [listing.to_dict() for listing in active_listings]
        credits_data = [credit.to_dict() for credit in credits]
        return render_template('profile.html',  user=current_user, listings=listings_data, credits=credits_data)
    else:
        return redirect(url_for('web.login'))
    