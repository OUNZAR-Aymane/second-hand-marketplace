from flask import Blueprint, jsonify, request, Response
from werkzeug.security import generate_password_hash
from database.models import *
from database.database import db
from datetime import timezone, datetime
from api.config import api_bp, ADMIN_EMAIL

@api_bp.route('/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([category.to_dict() for category in categories]), 200

@api_bp.route('/categories', methods=['POST'])
def create_category():
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: admin only'}), 403
    data = request.get_json()
    name = data.get("name")
    parent_id = data.get("parent_id")
    #check if name already exists
    existing_name = Category.query.filter_by(name=name).first()
    if existing_name:
        print(f"Warning: category '{name}' already exists.")
    new_category = Category(name=name, parent_id=parent_id)
    db.session.add(new_category)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return jsonify(new_category.to_dict()), 201

@api_bp.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    user_email = request.headers.get('X-User-Email')
    user = User.query.filter_by(email=user_email).first()
    if not user_email or not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: admin only'}), 403
    category = Category.query.filter_by(id=category_id).first()
    if not category:
        return jsonify({'error': 'Not found'}), 404
    if Category.query.filter_by(parent_id=category_id).first() or Listing.query.filter_by(category_id=category_id).first():
        return jsonify({'error': "Conflict: category has children or listings"}), 409
    db.session.delete(category)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)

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
    photos = data.get("photos", [])
    new_listing = Listing(
        seller_email=user_email,
        title=title,
        description=description,
        price_cents=price_cents,
        shipping_cents=shipping_cents,
        category_id=category_id,
        status=ListingStatus.ACTIVE,
        photos=photos,
        created_at=datetime.now(timezone.utc).isoformat() 
    )
    db.session.add(new_listing)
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
        if not user_email or user_email != listing.seller_email or user_email != ADMIN_EMAIL:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(listing.to_dict()), 200
    return jsonify(listing.to_dict()), 200

@api_bp.route('/listings/<int:listing_id>', methods=['PUT'])
def update_listing(listing_id):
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
    if listing.status != ListingStatus.ACTIVE:
        return jsonify({'error': 'Bad request: listing not active'}), 400
    data = request.get_json()
    listing.title = data.get("title", listing.title)
    listing.description = data.get("description", listing.description)
    listing.price_cents = data.get("price_cents", listing.price_cents)
    listing.shipping_cents = data.get("shipping_cents", listing.shipping_cents)
    listing.category_id = data.get("category_id", listing.category_id)
    listing.status = ListingStatus(data.get("status", listing.status.value))
    listing.photos = data.get("photos", listing.photos)
    listing.created_at = listing.created_at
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


@api_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    email = data.get("email")
    password = data.get('password')
    if not email or not password:
        return jsonify({"error": "email and password required"}), 400
    user = User.query.filter_by(email=email).first()
    if user:
            return jsonify({"error": "Conflict: email already exists"}, status=409, mimetype='application/json')
    new_user = User(email=email, credits_cents=0, password=generate_password_hash(password))
    db.session.add(new_user)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
    data = {"email": new_user.email, "credits_cents": new_user.credits_cents}
    resp = jsonify(data), 201
    return resp

@api_bp.route('/users/<string:email>', methods=['DELETE'])
def delete_user(email):
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: admin only'}), 403
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'Not found'}), 404
    db.session.delete(user)
    listings = Listing.query.filter_by(seller_email=email, status=ListingStatus.ACTIVE).all()
    for listing in listings :
        listing.status = ListingStatus.DELETED
        db.session.add(listing)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)





@api_bp.route('/addresses', methods=['GET'])
def get_addresses():
     user_email = request.headers.get('X-User-Email')
     if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
     user = User.query.filter_by(email=user_email).first()
     if not user:
         return jsonify({'error': 'User not found'}), 401
     addresses = Address.query.filter_by(user_id=user.id).all()
     return jsonify([address.to_dict() for address in addresses]), 200

@api_bp.route('/addresses', methods=['POST'])
def add_addresses():
     user_email = request.headers.get('X-User-Email')
     if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
     user = User.query.filter_by(email=user_email).first()
     if not user:
         return jsonify({'error': 'User not found'}), 401
     data = request.get_json()
     address = Address(
                line1=data.get('line1').strip(),
                line2=(data.get('line2') or "").strip() or None,
                city=data.get('city').strip(),
                postal_code=data.get('postal_code').strip(),
                user_id=user.id
        )
     db.session.add(address)
     try:
        db.session.commit()
     except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
     body = {'id': address.id, 'line1' : address.line1 , 'line2': address.line2, 'city' : address.city, 'postal_code' : address.postal_code}
     return jsonify(body), 201