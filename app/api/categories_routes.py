from flask import jsonify, request, Response
from ..database.models import Category, ListingStatus, User, Listing
from ..database.database import db
from .config import api_bp, ADMIN_EMAIL

@api_bp.route('/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([category.to_dict() for category in categories]), 200

@api_bp.route('/categories', methods=['POST'])
def create_category():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: admin only'}), 403
    admin = User.query.filter_by(email=ADMIN_EMAIL, is_deleted=False).first()
    if not admin:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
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
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: admin only'}), 403
    admin = User.query.filter_by(email=ADMIN_EMAIL, is_deleted=False).first()
    if not admin:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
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

@api_bp.route('/categories_with_listings', methods=['GET'])
def get_categories_with_listings():
    categories = Category.query.all()

    results = []

    for cat in categories:
        listings = Listing.query.filter_by(category_id=cat.id, status=ListingStatus.ACTIVE).all()

        if listings:

            listings_data = []
            for listing in listings:

                dict = listing.to_dict()
                thumbnail = next((p.url for p in listing.photos if p.is_thumbnail), None)
                dict['thumbnail_url'] = thumbnail
                listings_data.append(dict)
            results.append({
                "id": cat.id,
                "name": cat.name,
                "parent_id": cat.parent_id,
                "listings": listings_data})
                

    return jsonify(results), 200
