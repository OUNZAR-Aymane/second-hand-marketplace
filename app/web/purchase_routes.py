from .config import web_bp
from flask import abort, render_template, request
from flask_login import login_required, current_user
from ..database.models import Listing, Purchase, PurchaseStatus, User

@web_bp.route("/purchase", methods=["GET"])
@login_required
def purchase_page():
    purchase_id = request.args.get("id")
    purchase = Purchase.query.filter_by(id=purchase_id).first()
    if not purchase:
        abort(404)  
    if purchase.buyer_id != current_user.id and purchase.seller_id != current_user.id:
        abort(403)
    is_buyer = (purchase.buyer_id == current_user.id)
    is_seller = (purchase.seller_id == current_user.id)
    is_terminal = purchase.status in [PurchaseStatus.CLOSED, PurchaseStatus.REFUNDED]
    listing = Listing.query.filter_by(id=purchase.listing_id).first()
    listing_photos = [{"url": photo.url, "is_thumbnail": photo.is_thumbnail} for photo in listing.photos]

    return render_template("purchase.html", purchase=purchase, listing=listing, listing_photos=listing_photos, is_buyer=is_buyer, is_seller=is_seller, is_terminal=is_terminal, user=current_user if current_user.is_authenticated else None)