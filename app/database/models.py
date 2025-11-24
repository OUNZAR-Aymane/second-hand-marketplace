from .database import db
from sqlalchemy import CheckConstraint, func
from sqlalchemy.orm import validates
import enum
from email_validator import validate_email, EmailNotValidError
from flask_login import UserMixin
from sqlalchemy import Enum
from datetime import timezone, datetime

def normalize_email_value(email: str) -> str:
    try:
        return validate_email(email, check_deliverability=False).email
    except EmailNotValidError as exc:
        raise ValueError(f"Invalid email: {exc}")


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    email = db.Column(db.String(254), primary_key=True)  # RFC 5321 imposes a practical limit of 254 characters for an email address.
    credits_cents = db.Column(db.Integer, nullable= False)
    password = db.Column(db.String(200), nullable=False)

    # One-to-many: a user has many addresses
    addresses = db.relationship(
        "Address",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    __table_args__ = (
        CheckConstraint('credits_cents >= 0'),
        )
    @validates("email")
    def validate_email(self, key, email):
        return normalize_email_value(email)



class Address(db.Model):
    __tablename__ = 'addresses'
    id = db.Column(db.Integer, primary_key=True)
    line1 = db.Column(db.String(200), nullable=False)
    line2 = db.Column(db.String(200))
    city = db.Column(db.String(100), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    user_email = db.Column(db.String(254), db.ForeignKey('users.email'), nullable=False)
    user = db.relationship("User", back_populates="addresses")

    def to_dict(self):
        return {
            'id' : self.id,
            'line1' : self.line1,
            'line2' : self.line2,
            'city' : self.city,
            'postal_code' : self.postal_code
        }

    __table_args__ = (
        CheckConstraint(func.char_length(line1) >= 1),
        CheckConstraint(func.char_length(city) >= 1),
        CheckConstraint(func.char_length(postal_code) >= 1))
    
    @validates("user_email")
    def validate_email(self, key, user_email):
        return normalize_email_value(user_email)
    

class CreditTxnType(enum.Enum):
    TOPUP = "topup"
    PURCHASE = "purchase"
    REFUND = "refund"
    SALE_PAYOUT = "sale_payout"

class CreditTxn(db.Model):
    __tablename__ = 'credits'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.Enum(CreditTxnType), nullable=False)
    user_email = db.Column(db.String(254), db.ForeignKey('users.email'), nullable=False)
    user = db.relationship("User", back_populates="credits")
    amount_cents = db.Column(db.Integer, nullable=False)
    balance_after_cents = db.Column(db.Integer, nullable=False)
    related_purchase_id = db.Column(db.Integer, db.ForeignKey('purchases.id'))
    purchase = db.relationship('Purchase', backref='credits')
    created_at = db.Column(
        db.Text(),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type.value,
            'amount_cents': self.amount_cents,
            'balance_after_cents': self.balance_after_cents,
            'related_purchase_id': self.related_purchase_id,
            'created_at': self.created_at
        }
    
    __table_args__ = (
        CheckConstraint('balance_after_cents >= 0'),
        )


class PurchaseStatus(enum.Enum):
    PAID = "paid"
    DELIVERED = "delivered"
    CLOSED = "closed"
    REFUNDED = "refunded"


class Purchase(db.Model):
    __tablename__ = 'purchases'
    id = db.Column(db.Integer, primary_key=True)

    listing_id = db.Column(db.Integer, db.ForeignKey('listings.id'), nullable=False)
    listing = db.relationship('Listing', backref='purchases')

    buyer_email = db.Column(db.String(254), db.ForeignKey('users.email'), nullable=False)
    seller_email = db.Column(db.String(254), db.ForeignKey('users.email'), nullable=False)

    buyer = db.relationship("User", foreign_keys=[buyer_email], backref="purchases_as_buyer")
    seller = db.relationship("User", foreign_keys=[seller_email], backref="purchases_as_seller")

    item_price_cents = db.Column(db.Integer, nullable=False)
    shipping_cents = db.Column(db.Integer, nullable=False)
    insurance_part_cents = db.Column(db.Integer, nullable=False)
    total_cents = db.Column(db.Integer, nullable=False)
    address_id = db.Column(db.Integer, db.ForeignKey('addresses.id'), nullable=False)
    address = db.relationship('Address', backref='purchases')
    status = db.Column(db.Enum(PurchaseStatus), nullable=False)
    created_at = db.Column(
        db.Text(),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    def to_dict(self):
        return {
            'id': self.id,
            'listing_id': self.listing_id,
            'buyer_email': self.buyer_email,
            'seller_email': self.seller_email,
            'item_price_cents': self.item_price_cents,
            'shipping_cents': self.shipping_cents,
            'insurance_part_cents': self.insurance_part_cents,
            'total_cents': self.total_cents,
            'address': self.address.to_dict(),
            'status': self.status.value,
            'created_at': self.created_at
        }
    
    @validates("buyer_email")
    def validate_buyer_email(self, key, buyer_email):
        return normalize_email_value(buyer_email)
    
    @validates("seller_email")
    def validate_seller_email(self, key, seller_email):
        return normalize_email_value(seller_email)
    
    __table_args__ = (
        CheckConstraint('item_price_cents >= 0'),
        CheckConstraint('shipping_cents >= 0'),
        CheckConstraint('insurance_part_cents >= 0'),
        CheckConstraint('total_cents >= 0'))


class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(
        db.String(120),
        db.CheckConstraint("length(name) >= 1", name="check_name_length"),
        nullable=False)
    parent_id = db.Column(
        db.Integer,
        db.ForeignKey('categories.id'),
        db.CheckConstraint("parent_id IS NULL OR parent_id >= 1"))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id
        }


class Photo(db.Model):
    __tablename__ = 'photos'
    url = db.Column(
        db.Text(),
        db.CheckConstraint("url LIKE 'http://%' OR url LIKE 'https://%'", name="check_url_format"),
        primary_key=True)
    is_thumbnail = db.Column(
        db.Boolean,
        nullable=False)
    listing_id = db.Column(db.Integer, db.ForeignKey('listings.id'), nullable=False)
    listing = db.relationship('Listing', back_populates='photos')


class ListingStatus(enum.Enum):
    ACTIVE = "active"
    SOLD = "sold"
    DELETED = "deleted"


class Listing(db.Model):
    __tablename__ = 'listings'
    id = db.Column(db.Integer, primary_key=True)
    seller_email = db.Column(db.String(254), db.ForeignKey('users.email'), nullable=False)
    seller = db.relationship('User', backref='listings')
    title = db.Column(
        db.String(140),
        db.CheckConstraint("length(title) >= 1", name="check_title_length"),
        nullable=False)
    description = db.Column(
        db.String(5000),
        db.CheckConstraint("length(description) >= 1", name="check_description_length"),
        nullable=False)
    price_cents = db.Column(
        db.Integer,
        db.CheckConstraint('price_cents >= 0', name='check_price_non_negative'),
        nullable=False)
    shipping_cents = db.Column(
        db.Integer,
        db.CheckConstraint('shipping_cents >= 0', name='check_shipping_non_negative'),
        nullable=False)
    category_id = db.Column(
        db.Integer,
        db.ForeignKey('categories.id'),
        nullable=False)
    category = db.relationship('Category', backref='listings')
    status = db.Column(
        Enum(ListingStatus, name="listing_status"),
        nullable=False)
    photos = db.relationship('Photo', back_populates='listing', cascade="all, delete-orphan")
    created_at = db.Column(
        db.Text(),
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    """
    # créer l'héritage pour ListingWithTotals
    type = db.Column(db.String(50))
    __mapper_args__ = {
        "polymorphic_on": type,
        "polymorphic_identity": "listing",
    }"""

    def validate_photos(self):
        if not (1 <= len(self.photos) <= 12):
            raise ValueError("A listing must have between 1 and 12 photos.")    
        
        # Max 1 thumbnail
        thumbnails = [p for p in self.photos if p.is_thumbnail]
        if len(thumbnails) > 1:
            raise ValueError("Une annonce ne peut avoir qu'une seule miniature.")
        
        # Si aucune thumbnail → mettre le premier par défaut
        if len(thumbnails) == 0 and self.photos:
            self.photos[0].is_thumbnail = True

    def to_dict(self):
        return {
            'id': self.id,
            'seller_email': self.seller_email,
            'title': self.title,
            'description': self.description,
            'price_cents': self.price_cents,
            'shipping_cents': self.shipping_cents,
            'category_id': self.category_id,
            'status': self.status.value,
            'photos': [{'url': p.url, 'is_thumbnail': p.is_thumbnail} for p in self.photos],
            'created_at': self.created_at
        }

    @validates('seller_email')
    def validate_email(self, key, seller_email):
        return normalize_email_value(seller_email)
    

"""
class ListingWithTotals(Listing):
    __tablename__ = 'listings_with_totals'
    id = db.Column(db.Integer, db.ForeignKey('listings.id'), primary_key=True)
    insurance_part_cents = db.Column(
        db.Integer,
        db.CheckConstraint('insurance_part_cents >= 0', name='check_insurance_non_negative'),
        nullable=False)
    total_cents = db.Column(
        db.Integer,
        db.CheckConstraint('total_cents >= 0', name='check_total_non_negative'),
        nullable=False)

    __mapper_args__ = {
        "polymorphic_identity": "listing_with_totals",
    }
"""
"""
class UploadedPhotos(db.Model):
    __tablename__ = 'uploaded_photos'
    url = db.Column(
        db.Text(),
        db.CheckConstraint("url LIKE 'http://%' OR url LIKE 'https://%'", name="check_url_format"),
        primary_key=True)
    mime_type = db.Column(
        db.Text,
        db.CheckConstraint("mime_type LIKE 'image/%' ", name="check_mime_type"))
    """
class BuyerProtectionConfig(db.Model):
    __tablename__ = 'buyer_protection_config'
    id = db.Column(db.Integer, primary_key=True)
    ratio_percent = db.Column(db.Numeric, nullable=False)
    bias_cents = db.Column(db.Integer, nullable=False)
    __table_args__ = (
        CheckConstraint('ratio_percent >= 0'),
        CheckConstraint('bias_cents >= 0'),
        )
