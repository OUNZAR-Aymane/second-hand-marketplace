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