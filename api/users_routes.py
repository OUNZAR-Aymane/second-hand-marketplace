from flask import Blueprint, jsonify, request, Response
from werkzeug.security import generate_password_hash
from database.models import *
from database.database import db
from datetime import timezone, datetime
from api.config import api_bp, ADMIN_EMAIL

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