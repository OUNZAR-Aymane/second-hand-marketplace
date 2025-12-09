from flask import jsonify, request, Response
from ..database.models import Address, User
from ..database.database import db
from .config import api_bp, ADMIN_EMAIL

@api_bp.route('/addresses', methods=['GET'])
def get_addresses():
   user_email = request.headers.get('X-User-Email')
   if not user_email:
      return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
   user = User.query.filter_by(email=user_email, is_deleted=False).first()
   if not user:
      return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
   addresses = Address.query.filter_by(user_id=user.id).all()
   return jsonify([address.to_dict() for address in addresses]), 200


@api_bp.route('/addresses', methods=['POST'])
def add_address():
     user_email = request.headers.get('X-User-Email')
     if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
     user = User.query.filter_by(email=user_email, is_deleted=False).first()
     if not user:
         return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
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
     body = {'id': address.id, 
             'line1' : address.line1 , 
             'line2': address.line2, 
             'city' : address.city, 
             'postal_code' : address.postal_code
            }
     return jsonify(body), 201

@api_bp.route('/addresses/<int:address_id>', methods=['PUT'])
def update_address(address_id):
   user_email = request.headers.get('X-User-Email')
   if not user_email:
      return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
   user = User.query.filter_by(email=user_email, is_deleted=False).first()
   if not user:
      return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
   address = Address.query.filter_by(id=address_id).first()
   if not address:
      return jsonify({'error': 'Not found'}), 404
   if user_email != ADMIN_EMAIL:
      if address.user_id != user.id:
         return jsonify({'error': 'Forbidden: not owner'}), 403
   data = request.get_json()
   address.line1=data.get('line1').strip()
   address.line2=(data.get('line2') or "").strip() or None
   address.city=data.get('city').strip()
   address.postal_code=data.get('postal_code').strip()
   db.session.add(address)
   try:
      db.session.commit()
   except Exception as e:
      db.session.rollback()
      return jsonify({'error': 'Server error', 'detail': str(e)}), 500
   body = {'id': address.id, 
           'line1' : address.line1 , 
           'line2': address.line2, 
           'city' : address.city, 
           'postal_code' : address.postal_code
         }
   return jsonify(body), 200

@api_bp.route('/addresses/<int:address_id>', methods=['DELETE'])
def delete_address(address_id):
   user_email = request.headers.get('X-User-Email')
   if not user_email:
      return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
   user = User.query.filter_by(email=user_email, is_deleted=False).first()
   if not user:
      return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
   address = Address.query.filter_by(id=address_id).first()
   if not address:
      return jsonify({'error': 'Not found'}), 404
   if user_email != ADMIN_EMAIL:
      if address.user_id != user.id:
         return jsonify({'error': 'Forbidden: not owner'}), 403
   db.session.delete(address)
   try:
      db.session.commit()
   except Exception as e:
      db.session.rollback()
      return jsonify({'error': 'Server error', 'detail': str(e)}), 500
   return Response(status=204)