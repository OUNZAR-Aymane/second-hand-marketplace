from flask import jsonify, request, Response
from ..database.models import User, Purchase, Listing, ListingStatus, BuyerProtectionConfig, Address, PurchaseStatus, CreditTxn, CreditTxnType
from ..database.database import db
from datetime import timezone, datetime
from .config import api_bp, ADMIN_EMAIL, round_half_up
@api_bp.route('/purchases', methods=['GET'])
def get_purchases():
    user_email = request.headers.get('X-User-Email')
    role = request.args.get('role')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email).first()
    if not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if role == 'buyer':
        purchases = Purchase.query.filter_by(buyer_email=user_email).all()
    elif role == 'seller':
        purchases = Purchase.query.filter_by(seller_email=user_email).all()
    purchases_dicts = [purchase.to_dict() for purchase in purchases]
    return jsonify(purchases_dicts), 200

@api_bp.route('/purchases', methods=['POST'])
def create_purchase():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email).first()
    if not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    data = request.get_json()
    listing_id = data.get('listing_id')
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        return jsonify({'error': 'Not found'}), 404
    if user.email == listing.seller_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if listing.status != ListingStatus.ACTIVE:
        return jsonify({'error': 'Bad request: listing not active'}), 400
    seller_email = listing.seller_email
    item_price_cents = listing.price_cents
    shipping_cents = listing.shipping_cents
    buyer_protection_config = BuyerProtectionConfig.query.first()
    b = buyer_protection_config.bias_cents
    r = buyer_protection_config.ratio_percent
    percent_part = round_half_up(item_price_cents * r / 100)
    insurance_part_cents = int(percent_part) + b
    total_cents = item_price_cents + shipping_cents + insurance_part_cents
    address_id = data.get('address_id')
    address = Address.query.filter_by(id=address_id).first()
    if not address:
        return jsonify({'error': 'Not found'}), 404
    status = PurchaseStatus.PAID
    new_purchase = Purchase(
        listing_id=listing.id,
        buyer_email=user_email,
        seller_email=seller_email,
        item_price_cents=item_price_cents,
        shipping_cents=shipping_cents,
        insurance_part_cents=insurance_part_cents,
        total_cents=total_cents,
        address_id=address.id,
        status=status,
        created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    listing.status = ListingStatus.SOLD
    user.credits_cents -= total_cents
    seller = User.query.filter_by(email=seller_email).first()
    seller.credits_cents += item_price_cents + shipping_cents
    puchase_txn = CreditTxn(
        type=CreditTxnType.PURCHASE,
        user_email=user.email,
        amount_cents=-total_cents,
        balance_after_cents=user.credits_cents,
        related_purchase_id=new_purchase.id,
        created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    sale_payout_txn = CreditTxn(
        type=CreditTxnType.SALE_PAYOUT,
        user_email=seller.email,
        amount_cents=item_price_cents + shipping_cents,
        balance_after_cents=seller.credits_cents,
        related_purchase_id=new_purchase.id,
        created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    db.session.add(new_purchase)
    db.session.add(listing)
    db.session.add(user)
    db.session.add(seller)
    db.session.add(puchase_txn)
    db.session.add(sale_payout_txn)
    try :
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return jsonify(new_purchase.to_dict()), 201

@api_bp.route('/purchases/<int:purchase_id>', methods=['GET'])
def get_purchase(purchase_id):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        user = User.query.filter_by(email=user_email).first()
        if not user:
            return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    purchase = Purchase.query.filter_by(id=purchase_id).first()
    if not purchase:
        return jsonify({'error': 'Not found'}), 404
    if user_email != ADMIN_EMAIL:
        if purchase.buyer_email != user.email and purchase.seller_email != user.email:
            return jsonify({'error': 'Forbidden: not owner'}), 403

    return jsonify(purchase.to_dict()), 200
    
@api_bp.route('/purchases/<int:purchase_id>/declare', methods=['POST'])
def declare_purchase(purchase_id):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email).first()
    if not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    purchase = Purchase.query.filter_by(id=purchase_id).first()
    if not purchase:
        return jsonify({'error': 'Not found'}), 404
    if purchase.buyer_email != user.email:
        return jsonify({'error': 'Forbidden: not owner'}), 403
    if purchase.status == PurchaseStatus.CLOSED or purchase.status == PurchaseStatus.REFUNDED:
        return jsonify({'error': 'Conflict: purchase is already terminal'}), 409
    else:
        status = request.get_json().get('status')
        if status == 'OK':
            purchase.status = PurchaseStatus.CLOSED
            db.session.add(purchase)
        elif status == 'NOT_RECEIVED' or status == 'NOT_AS_DESCRIBED':
            user.credits_cents += purchase.item_price_cents + purchase.shipping_cents
            refund_txn = CreditTxn(type=CreditTxnType.REFUND,
                                   user_email=user.email,
                                   amount_cents=purchase.item_price_cents + purchase.shipping_cents,
                                   balance_after_cents=user.credits_cents,
                                   related_purchase_id=purchase.id,
                                   created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
            purchase.status = PurchaseStatus.REFUNDED
            db.session.add(user)
            db.session.add(refund_txn)
            db.session.add(purchase)
        try :
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': 'Server error', 'detail': str(e)}), 500
        return Response(status=200)

        