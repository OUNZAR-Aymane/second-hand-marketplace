from flask import Blueprint, jsonify, make_response, request, redirect, url_for, flash, Response
from werkzeug.security import generate_password_hash, check_password_hash
from database.models import *
from database.database import db

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([category.to_dict() for category in categories]), 200

@api_bp.route('/categories', methods=['POST'])
def create_category():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != 'admin@imt.test':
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
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != 'admin@imt.test':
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