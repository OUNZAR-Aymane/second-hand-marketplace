from flask import jsonify, request
from sqlalchemy import desc
from ..database.models import User, CreditTxn, CreditTxnType, Purchase
from ..database.database import db
from datetime import timezone, datetime
from .config import api_bp

@api_bp.route('/credits/topup', methods=['POST'])
def add_topup():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email).first()
    if not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    amount_cents = request.get_json().get('amount_cents')
    if amount_cents > 0:
        user.credits_cents += amount_cents
        topup_txn = CreditTxn(
            type=CreditTxnType.TOPUP,
            amount_cents=amount_cents,
            balance_after_cents=user.credits_cents,
            related_purchase_id=None,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        )
        db.session.add(user)
        db.session.add(topup_txn)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': 'Server error', 'detail': str(e)}), 500
        return jsonify({'balance_cents': user.credits_cents}), 201
    
@api_bp.route('/credits/ledger', methods=['GET'])
def get_ledger():
    user_email = request.headers.get('X-User-Email')
    if not user_email:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    user = User.query.filter_by(email=user_email).first()
    if not user:
        return jsonify({'error': 'Unauthorized: missing X-User-Email'}), 401
    txns = CreditTxn.query.join(Purchase, CreditTxn.related_purchase_id == Purchase.id).filter_by(buyer_email=user.email).order_by(desc(CreditTxn.created_at)).all()
    ledger = []
    for txn in txns:
        ledger.append(txn.to_dict())
    return jsonify({'balance_cents': user.credits_cents, 'txns': ledger}), 200
    

