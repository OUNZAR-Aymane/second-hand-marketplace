from app.database.models import ListingStatus
from .config import web_bp
from flask_login import login_required, current_user
from flask import redirect, render_template, url_for

@web_bp.route('/profile')
@login_required
def profile():
    if current_user.is_authenticated:
        active_listings = [listing for listing in current_user.listings if listing.status == ListingStatus.ACTIVE]
        listings_data = [listing.to_dict_with_totals() for listing in sorted(active_listings, key=lambda l: l.created_at, reverse=True)]

        addresses = current_user.addresses
        addresses_data = [address.to_dict() for address in addresses]

        credits = current_user.credits
        credits_data = [credit.to_dict() for credit in sorted(credits, key=lambda c: c.created_at, reverse=True)]
        buyer_purchases = [
            {
                'id': p.id,
                'title': p.listing.title,
                'status': p.status.value,
                'counterparty_email': p.seller.email,
                'total_cents': p.total_cents,
                'created_at': p.created_at,
            }
            for p in sorted(current_user.purchases_as_buyer, key=lambda p: p.created_at, reverse=True)
        ]

        seller_sales = [
            {
                'id': p.id,
                'title': p.listing.title,
                'status': p.status.value,
                'counterparty_email': p.buyer.email,
                'payout_cents': p.item_price_cents + p.shipping_cents,
                'created_at': p.created_at,
            }
            for p in sorted(current_user.purchases_as_seller, key=lambda p: p.created_at, reverse=True)
        ]

        favourite_listings = [ listing for listing in current_user.favourite_listings if listing.status == ListingStatus.ACTIVE]

        return render_template(
            'profile.html',
            user=current_user,
            listings=listings_data,
            addresses=addresses_data,
            credits=credits_data,
            purchases_buyer=buyer_purchases,
            purchases_seller=seller_sales,
            favourite_listings=favourite_listings
        )
    else:
        return redirect(url_for('web.login'))
    