from flask import jsonify, request, Response
from ..database.models import User, Listing, ListingStatus, Photo
from ..database.database import db
from datetime import timezone, datetime
from .config import api_bp, ADMIN_EMAIL

@api_bp.route('/listings', methods=['POST'])    
def create_listing():
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    data = request.get_json()
    title = data.get("title")
    description = data.get("description")
    price_cents = data.get("price_cents")
    shipping_cents = data.get("shipping_cents")
    category_id = data.get("category_id")
    photos_data = data.get("photos", [])
    photos = [Photo(url=p['url'], is_thumbnail=p['is_thumbnail']) for p in photos_data]
    new_listing = Listing(
        seller_email=user_email,
        title=title,
        description=description,
        price_cents=price_cents,
        shipping_cents=shipping_cents,
        category_id=category_id,
        status=ListingStatus.ACTIVE,
        photos=photos,
        created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    db.session.add(new_listing)
    try:
        new_listing.validate_photos()
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return jsonify(new_listing.to_dict()), 201

@api_bp.route('/listings/<int:listing_id>', methods=['GET'])
def get_listing(listing_id):
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        return jsonify({'error': 'Not found'}), 404
    user_email = request.headers.get('X-User-Email')
    if listing.status == ListingStatus.DELETED:
        if not user_email or user_email != listing.seller_email or user_email != ADMIN_EMAIL:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(listing.to_dict()), 200
    return jsonify(listing.to_dict()), 200

@api_bp.route('/listings/<int:listing_id>', methods=['PUT'])
def update_listing(listing_id):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email!= ADMIN_EMAIL:
        user = User.query.filter_by(email=user_email).first()
        if not user:
            return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        return jsonify({'error': 'Not found'}), 404
    if listing.seller_email != user_email and user_email != ADMIN_EMAIL:
        if listing.seller_email != user_email:
            return jsonify({'error': 'Forbidden: not owner'}), 403
        elif user_email != ADMIN_EMAIL:
            return jsonify({'error': 'Forbidden: admin only'}), 403
    if listing.status != ListingStatus.ACTIVE:
        return jsonify({'error': 'Bad request: listing not active'}), 400
    data = request.get_json()
    
    # All mutable fields must be provided; missing fields are cleared/overwritten
    if "title" not in data:
        return jsonify({'error': 'Bad request: title is required'}), 400
    if "price_cents" not in data:
        return jsonify({'error': 'Bad request: price_cents is required'}), 400
    if "shipping_cents" not in data:
        return jsonify({'error': 'Bad request: shipping_cents is required'}), 400
    if "category_id" not in data:
        return jsonify({'error': 'Bad request: category_id is required'}), 400
    if "photos" not in data:
        return jsonify({'error': 'Bad request: photos is required'}), 400
    
    listing.title = data["title"]
    listing.description = data.get("description")  # Optional field, can be None
    listing.price_cents = data["price_cents"]
    listing.shipping_cents = data["shipping_cents"]
    listing.category_id = data["category_id"]
    
    # Replace photos array entirely
    photos_data = data["photos"]
    listing.photos = [Photo(url=p['url'], is_thumbnail=p['is_thumbnail']) for p in photos_data]
    
    db.session.add(listing)
    try:
        listing.validate_photos()
        db.session.commit() 
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return jsonify(listing.to_dict()), 200

@api_bp.route('/listings/<int:listing_id>', methods=['DELETE'])
def delete_listing(listing_id):
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        return jsonify({'error': 'Not found'}), 404
    if listing.seller_email != user_email and user_email != ADMIN_EMAIL:
        if listing.seller_email != user_email:
            return jsonify({'error': 'Forbidden: not owner'}), 403
        elif user_email != ADMIN_EMAIL:
            return jsonify({'error': 'Forbidden: admin only'}), 403
    if listing.status == ListingStatus.SOLD and user_email == listing.seller_email:
        return jsonify({'error': 'Forbidden: not owner'}), 403
    listing.status = ListingStatus.DELETED
    db.session.add(listing)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)