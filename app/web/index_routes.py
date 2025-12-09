from .config import web_bp
from flask import render_template
from app.database.models import ListingStatus, Listing, Category
from flask_login import current_user

@web_bp.route('/')
def index():
    listings = Listing.query.filter_by(status=ListingStatus.ACTIVE).all()
    listings_ordered = [listing.to_dict_with_totals() for listing in sorted(listings, key=lambda l: l.created_at, reverse=True)]
    categories = Category.query.all()
    return render_template('index.html', user = current_user, listings=listings_ordered, categories=categories)