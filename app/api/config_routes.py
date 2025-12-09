from flask import jsonify, request, Response
from ..database.models import BuyerProtectionConfig, User
from ..database.database import db
from .config import api_bp, ADMIN_EMAIL

@api_bp.route('/config/buyer-protection', methods=['GET'])
def get_config():
    config = BuyerProtectionConfig.query.first()
    config = {
        "ratio_percent": float(config.ratio_percent),
        "bias_cents": config.bias_cents
    }
    return jsonify(config), 200

@api_bp.route('/config/buyer-protection', methods=['PUT'])
def update_config():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({"error": "Unauthorized: missing X-User-Email"}), 401
    if user_email != ADMIN_EMAIL:
        return jsonify({"error": "Forbidden: admin only"}), 403
    admin = User.query.filter_by(email=ADMIN_EMAIL, is_deleted=False).first()
    if not admin:
        return jsonify({"error": "Unauthorized: missing X-User-Email"}), 401
    data = request.get_json()
    ratio_percent = data.get('ratio_percent')
    bias_cents = data.get('bias_cents')
    
    config = BuyerProtectionConfig.query.first()
    if config is None:
        config = BuyerProtectionConfig(ratio_percent=ratio_percent, bias_cents=bias_cents)
        db.session.add(config)
    else:
        config.ratio_percent = ratio_percent
        config.bias_cents = bias_cents
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Server error', 'detail': str(e)}), 500
    return Response(status=200)