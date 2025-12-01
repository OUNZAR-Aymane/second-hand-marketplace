from .config import web_bp
from flask import render_template, request
from flask_login import login_required, current_user
from ..database.models import Listing, User

@web_bp.route("/purchase", methods=["GET"])
@login_required
def purchase_page():
    purchase_id = request.args.get("purchase_id")
    listing = Listing.query.filter_by(id=purchase_id).first()
    return render_template("purchase.html", listing=listing, user=current_user if current_user.is_authenticated else None)