from .database import db
from sqlalchemy import CheckConstraint, func
from sqlalchemy.orm import validates
import enum
from email_validator import EmailSyntaxError, validate_email, EmailNotValidError
from flask_login import UserMixin
from sqlalchemy import Enum
from datetime import timezone, datetime


def round_half_up(x):
    if x%1<0.5:
        return int(x)
    return int(x) + 1


def normalize_email_value(email: str) -> str:
    try:
        return validate_email(email, check_deliverability=False).email
    except (EmailSyntaxError, EmailNotValidError):
        # allow special-use or reserved domains (like .test, .localhost) for development
        return email

favourite_listings = db.Table(
    "favourite_listings",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id")),
    db.Column("listing_id", db.Integer, db.ForeignKey("listings.id")),
)


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), unique=True, nullable=False)  # RFC 5321 imposes a practical limit of 254 characters for an email address.
    credits_cents = db.Column(db.Integer, nullable= False)
    password = db.Column(db.String(200), nullable=False)
    is_deleted = db.Column(db.Boolean, default=False)
    favourite_listings = db.relationship(
        "Listing",
        secondary=favourite_listings,
        backref="favoured_by_users"
    )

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
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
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
    

class CreditTxnType(enum.Enum):
    TOPUP = "topup"
    PURCHASE = "purchase"
    REFUND = "refund"
    SALE_PAYOUT = "sale_payout"

class CreditTxn(db.Model):
    __tablename__ = 'credits'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.Enum(CreditTxnType), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship("User", backref="credits")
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

    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    buyer = db.relationship("User", foreign_keys=[buyer_id], backref="purchases_as_buyer")
    seller = db.relationship("User", foreign_keys=[seller_id], backref="purchases_as_seller")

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
            'buyer_email': self.buyer.email,
            'seller_email': self.seller.email,
            'item_price_cents': self.item_price_cents,
            'shipping_cents': self.shipping_cents,
            'insurance_part_cents': self.insurance_part_cents,
            'total_cents': self.total_cents,
            'address': self.address.to_dict(),
            'status': self.status.value,
            'created_at': self.created_at
        }
    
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
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(
        db.Text(),
        db.CheckConstraint("url LIKE 'http://%' OR url LIKE 'https://%'", name="check_url_format"),
        nullable=False)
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
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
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

    def to_dict(self):
        return {
            'id': self.id,
            'seller_email': self.seller.email,
            'title': self.title,
            'description': self.description,
            'price_cents': self.price_cents,
            'shipping_cents': self.shipping_cents,
            'category_id': self.category_id,
            'status': self.status.value,
            'photos': [{'url': p.url, 'is_thumbnail': p.is_thumbnail} for p in self.photos],
            'created_at': self.created_at
        }
    
    def calculate_insurance_part_cents(self):
        buyer_protection_config = BuyerProtectionConfig.query.first()
        b = buyer_protection_config.bias_cents
        r = buyer_protection_config.ratio_percent
        percent_part = round_half_up(self.price_cents * r / 100)
        insurance_part_cents = int(percent_part) + b
        return insurance_part_cents

    def calculate_total_cents(self, protection_cents):
        total_cents = self.price_cents + self.shipping_cents + protection_cents
        return total_cents

    def to_dict_with_totals(self):
        data = self.to_dict()
        protection_cents = self.calculate_insurance_part_cents()
        total_cents = self.calculate_total_cents(protection_cents)
        data['total_cents'] = total_cents
        data['insurance_part_cents'] = protection_cents
        return data
    

class BuyerProtectionConfig(db.Model):
    __tablename__ = 'buyer_protection_config'
    id = db.Column(db.Integer, primary_key=True)
    ratio_percent = db.Column(db.Numeric, nullable=False)
    bias_cents = db.Column(db.Integer, nullable=False)
    __table_args__ = (
        CheckConstraint('ratio_percent >= 0'),
        CheckConstraint('bias_cents >= 0'),
        )
