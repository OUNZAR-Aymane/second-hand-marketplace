from flask import jsonify, request, Response
from werkzeug.security import generate_password_hash
from ..database.models import User, Listing, ListingStatus
from email_validator import validate_email, EmailNotValidError
from ..database.database import db
from .config import api_bp, ADMIN_EMAIL

@api_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    email = data.get("email")
    try:
        validate_email(email, check_deliverability=False, test_environment=True)
    except EmailNotValidError:
        return jsonify({"error": "Invalid email format"}), 400
    password = data.get('password')
    if not email or not password:
        return jsonify({"error": "email and password required"}), 400
    user = User.query.filter_by(email=email, is_deleted=False).first()
    if user:
        return jsonify({"error": "Conflict: email already exists"}), 409
    new_user = User(email=email, credits_cents=0, password=generate_password_hash(password))
    db.session.add(new_user)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    data = {"email": new_user.email, "credits_cents": new_user.credits_cents}
    return jsonify(data), 201

@api_bp.route('/users/<string:email>', methods=['DELETE'])
def delete_user(email):
    user_email = request.headers.get('X-User-Email')
    if email == ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: cannot delete admin user'}), 403
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({'error': 'Forbidden: admin only'}), 403
    admin = User.query.filter_by(email=ADMIN_EMAIL, is_deleted=False).first()
    if not admin:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=email, is_deleted=False).first()
    if not user:
        return jsonify({'error': 'Not found'}), 404
    # Hide all active listings
    listings = Listing.query.filter_by(seller_id=user.id, status=ListingStatus.ACTIVE).all()
    for listing in listings:
        listing.status = ListingStatus.DELETED
        db.session.add(listing)

    # Logically delete user
    user.is_deleted = True
    db.session.add(user)
    try:
        db.session.commit()
    except Exception as e:
        print("DELETE USER ERROR:", e)
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=204)
