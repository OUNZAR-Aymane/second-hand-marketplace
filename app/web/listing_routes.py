from .config import web_bp
from flask import render_template, request
from flask_login import login_required, current_user
from ..database.models import Listing


@web_bp.route('/new_listing')
@login_required
def create_listing():
    return render_template('new_listing.html')


@web_bp.route("/listing", methods=["GET"])
def listing_page():
    listing_id = request.args.get("id")
    listing = Listing.query.filter_by(id=listing_id).first()

    return render_template("listing.html", listing= listing, user_email= current_user.email if current_user.is_authenticated else None)