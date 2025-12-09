from flask import jsonify, request, Response
from ..database.models import User, Listing, ListingStatus, Photo
from ..database.database import db
from datetime import timezone, datetime
from .config import api_bp, ADMIN_EMAIL

def validate_photos(photos_data):
    if not (1 <= len(photos_data) <= 12):
        return jsonify({'error': 'Bad request: listing must have between 1 and 12 photos'}), 400
    thumbnails = [p for p in photos_data if p.get('is_thumbnail', False)]
    if len(thumbnails) > 1:
        return jsonify({'error': 'Bad request: listing can have at most one thumbnail'}), 400
    # If no thumbnail, set the first photo as thumbnail
    if len(thumbnails) == 0 and photos_data:
        photos_data[0]['is_thumbnail'] = True
    return None

@api_bp.route('/listings', methods=['POST'])    
def create_listing():
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    data = request.get_json()
    title = data.get("title")
    description = data.get("description")
    price_cents = data.get("price_cents")
    shipping_cents = data.get("shipping_cents")
    category_id = data.get("category_id")
    photos_data = data.get("photos", [])
    # Validate photos before creating listing
    validation_response = validate_photos(photos_data)
    if validation_response:
        return validation_response
    
    new_listing = Listing(
        seller_id=user.id,
        title=title,
        description=description,
        price_cents=price_cents,
        shipping_cents=shipping_cents,
        category_id=category_id,
        status=ListingStatus.ACTIVE,
        created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    db.session.add(new_listing)
    db.session.flush()
    for p in photos_data:
        photo = Photo(url=p['url'], is_thumbnail=p.get('is_thumbnail', False), listing_id=new_listing.id)
        db.session.add(photo)
    try:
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
        if not user_email or user_email != listing.seller.email or user_email != ADMIN_EMAIL:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(listing.to_dict()), 200
    return jsonify(listing.to_dict()), 200

@api_bp.route('/listings/<int:listing_id>', methods=['PUT'])
def update_listing(listing_id):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        return jsonify({'error': 'Not found'}), 404
    if listing.seller.email != user_email and user_email != ADMIN_EMAIL:
        if listing.seller.email != user_email:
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
    
    photos_data = data["photos"]
    
    validation_response = validate_photos(photos_data)
    if validation_response:
        return validation_response

    listing.title = data["title"]
    listing.description = data.get("description")  # Optional field, can be None
    listing.price_cents = data["price_cents"]
    listing.shipping_cents = data["shipping_cents"]
    listing.category_id = data["category_id"]

    listing.photos.clear()
    # Replace photos array entirely
    for p in photos_data:
        photo = Photo(url=p['url'], is_thumbnail=p.get('is_thumbnail', False), listing_id=listing.id)
        db.session.add(photo)
    db.session.add(listing)
    try:
        db.session.commit() 
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return jsonify(listing.to_dict()), 200

@api_bp.route('/listings/<int:listing_id>', methods=['DELETE'])
def delete_listing(listing_id):
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    listing = Listing.query.filter_by(id=listing_id).first()
    if not listing:
        return jsonify({'error': 'Not found'}), 404
    if listing.seller.email != user_email and user_email != ADMIN_EMAIL:
        if listing.seller.email != user_email:
            return jsonify({'error': 'Forbidden: not owner'}), 403
        elif user_email != ADMIN_EMAIL:
            return jsonify({'error': 'Forbidden: admin only'}), 403
    if listing.status == ListingStatus.SOLD and user_email == listing.seller.email:
        return jsonify({'error': 'Forbidden: not owner'}), 403
    listing.status = ListingStatus.DELETED
    db.session.add(listing)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)

@api_bp.route("/listings_by_user/<int:user_id>", methods=["GET"])
def get_listings_by_user(user_id):
    listings = Listing.query.filter_by(seller_id=user_id).all()
    listings_data = []
    for listing in listings:
        dict = listing.to_dict()
        thumbnail = next((p.url for p in listing.photos if p.is_thumbnail), None)
        dict['thumbnail_url'] = thumbnail
        listings_data.append(dict)
    return jsonify(listings_data)


@api_bp.route("/listings/favourites", methods=["GET"])
def get_favourite_listings():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user:
        return jsonify({'error': 'Unauthorized: invalid X-User-Email'}), 401
    listings = user.favourite_listings
    listings_data = []
    for listing in listings:
        dict = listing.to_dict()
        thumbnail = next((p.url for p in listing.photos if p.is_thumbnail), None)
        dict['thumbnail_url'] = thumbnail
        listings_data.append(dict)
    return jsonify(listings_data)

@api_bp.route("/listings/favourites/<int:listing_id>", methods=["POST"])
def add_favourite_listing(listing_id):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user:
        return jsonify({'error': 'Unauthorized: invalid X-User-Email'}), 401
    ListingToAdd = Listing.query.filter_by(id=listing_id).first()
    if not ListingToAdd:
        return jsonify({'error': 'Not found'}), 404
    if ListingToAdd.seller.email == user_email:
        return jsonify({'error': 'Forbidden: cannot favourite your own listing'}), 403
    if ListingToAdd in user.favourite_listings:
        return jsonify({'error': 'Conflict: already favourited'}), 409
    user.favourite_listings.append(ListingToAdd) 
    db.session.add(user)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)


@api_bp.route("/listings/favourites/<int:listing_id>", methods=["DELETE"])
def delete_favourite_listing(listing_id):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email, is_deleted=False).first()
    if not user:
        return jsonify({'error': 'Unauthorized: invalid X-User-Email'}), 401
    ListingToRemove = Listing.query.filter_by(id=listing_id).first()
    if not ListingToRemove:
        return jsonify({'error': 'Not found'}), 404
    if ListingToRemove not in user.favourite_listings:
        return jsonify({'error': 'Not found'}), 404
    user.favourite_listings.remove(ListingToRemove)  
    db.session.add(user)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)