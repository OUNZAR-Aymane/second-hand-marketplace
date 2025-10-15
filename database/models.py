from database.database import db, init_database
from sqlalchemy import CheckConstraint, func
from sqlalchemy.orm import validates
import enum
from email_validator import validate_email, EmailNotValidError


class User(db.Model):
    email = db.column(db.String(254), primery_key=True)  # RFC 5321 imposes a practical limit of 254 characters for an email address.
    credits_cents = db.column(db.Integer)
    __table_args__ = (
        CheckConstraint('credits_cents >= 0'))
    @validates("email")
    def validate_email(self, key, email):
        try:
            v = validate_email(email)
            return v.email  # normalized form
        except EmailNotValidError as e:
            raise ValueError(f"Invalid email: {e}")



class Address(db.Model):
    id = db.column(db.Integer, primery_key=True)
    line1 = db.column(db.String(200))
    line2 = db.column(db.String(200), nullable=False)
    city = db.column(db.String(100), nullable=False)
    
    postal_code = db.column(db.String(20), nullable=False)
    __table_args__ = (
        CheckConstraint(func.char_length(line1) >= 1),
        CheckConstraint(func.char_length(city) >= 1),
        CheckConstraint(func.char_length(postal_code) >= 1))

class CreditTxnType(enum.Enum):
    topup = 0
    purchase = 1
    refund = 3
    sale_payout = 4


class CreditTnx(db.Model):
    id = db.column(db.Integer, primery_key=True)
    type = db.column(db.Enum(CreditTxnType))
    amount_cents = db.column(db.Integer)
    balance_after_cents = db.column(db.Integer)
    related_purchase_id = db.column(db.Integer, db.ForeignKey('purchase.id'), nullable=True)
    purchase = db.relationship('Purchase', backref='creditTnx')
    created_at = db.column(db.DateTime)
    __table_args__ = (
        CheckConstraint('balance_after_cents >= 0'))


class PurchaseStatus(enum.Enum):
    paid = 1
    paid = 2
    closed = 3
    refunded = 4


class Purchase(db.Model):
    id = db.column(db.Integer, primery_key=True)
    listing_id = db.column(db.Integer, db.ForeignerKey('listing.id'))
    listing = db.relationship('Listing', backref='purchase')
    buyer_email = db.column(db.String(254), db.ForeignerKey('buyer.email'))
    buyer = db.relationship('User', backref='purchase')
    seller_email = db.column(db.String(254), db.ForeignerKey('seller.email'))
    seller = db.relationship('User', backref='purchase')
    item_price_cents = db.column(db.Integer)
    shipping_cents = db.column(db.Integer)
    insurance_part_cents = db.column(db.Integer)
    total_cents = db.Column(db.Integer)
    address = db.coulumn(db.Integer)
    status = db.Column(db.Enum(PurchaseStatus))
    created_at = db.column(db.DateTime)
    __table_args__ = (
        CheckConstraint('item_price_cents >= 0'),
        CheckConstraint('shipping_cents >= 0'),
        CheckConstraint('insurance_part_cents >= 0'),
        CheckConstraint('total_cents >= 0'))