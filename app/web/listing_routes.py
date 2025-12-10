from .config import web_bp
from flask import abort, render_template, request
from flask_login import login_required, current_user
from ..database.models import Listing


@web_bp.route('/new_listing')
@login_required
def create_listing():
    return render_template('create_listing.html')


@web_bp.route("/listing", methods=["GET"])
def listing_page():
    listing_id = request.args.get("id")
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        abort(404)

    listing_data = listing.to_dict_with_totals()

    listing_photos = [
        {"url": photo.url, "is_thumbnail": photo.is_thumbnail}
        for photo in listing.photos
    ]

    user_obj = current_user if current_user.is_authenticated else None

    is_seller = user_obj and listing.seller_id == user_obj.id

    return render_template(
        "listing_page.html",
        listing_data=listing_data,
        listing=listing,
        listing_photos=listing_photos,
        user=user_obj,
        is_seller=is_seller,
    )
