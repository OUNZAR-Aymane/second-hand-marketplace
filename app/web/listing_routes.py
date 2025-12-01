from .config import web_bp
from flask import render_template, request
from flask_login import login_required, current_user
from ..database.models import Listing, User


@web_bp.route('/new_listing')
@login_required
def create_listing():
    return render_template('create_listing.html')


@web_bp.route("/listing", methods=["GET"])
def listing_page():
    listing_id = request.args.get("listing_id")
    listing = Listing.query.filter_by(id=listing_id).first()
    return render_template("listing_page.html", listing= listing, user=current_user if current_user.is_authenticated else None)
