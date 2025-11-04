from database.database import db
from sqlalchemy import CheckConstraint, func
from sqlalchemy.orm import validates
import enum
from email_validator import validate_email, EmailNotValidError
from flask_login import UserMixin
from sqlalchemy import Enum
import pytz
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), nullable=False, unique=True)  # RFC 5321 imposes a practical limit of 254 characters for an email address.
    credits_cents = db.Column(db.Integer)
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
        try:
            v = validate_email(email, check_deliverability=False)
            return v.email  # normalized form
        except EmailNotValidError as e:
            raise ValueError(f"Invalid email: {e}")



class Address(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    line1 = db.Column(db.String(200))
    line2 = db.Column(db.String(200), nullable=True)
    city = db.Column(db.String(100), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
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
    topup = 0
    purchase = 1
    refund = 3
    sale_payout = 4


class CreditTnx(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.Enum(CreditTxnType))
    amount_cents = db.Column(db.Integer)
    balance_after_cents = db.Column(db.Integer)
    related_purchase_id = db.Column(db.Integer, db.ForeignKey('purchase.id'), nullable=True)
    purchase = db.relationship('Purchase', backref='creditTnx')
    created_at = db.Column(db.DateTime)
    __table_args__ = (
        CheckConstraint('balance_after_cents >= 0'),
        )


class PurchaseStatus(enum.Enum):
    paid = 1
    delivered = 2
    closed = 3
    refunded = 4


class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    listing_id = db.Column(db.Integer, db.ForeignKey('listing.id'))
    listing = db.relationship('Listing', backref='purchase')

    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    buyer = db.relationship("User", foreign_keys=[buyer_id], backref="purchases_as_buyer")
    seller = db.relationship("User", foreign_keys=[seller_id], backref="purchases_as_seller")

    buyer_email  = db.Column(db.String(254), nullable=False)
    seller_email = db.Column(db.String(254), nullable=False)

    item_price_cents = db.Column(db.Integer)
    shipping_cents = db.Column(db.Integer)
    insurance_part_cents = db.Column(db.Integer)
    total_cents = db.Column(db.Integer)
    address = db.Column(db.Integer)
    status = db.Column(db.Enum(PurchaseStatus))
    created_at = db.Column(db.DateTime)
    __table_args__ = (
        CheckConstraint('item_price_cents >= 0'),
        CheckConstraint('shipping_cents >= 0'),
        CheckConstraint('insurance_part_cents >= 0'),
        CheckConstraint('total_cents >= 0'))


class Category(db.Model):
    __tablename__ = 'category'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(
        db.String(120),
        db.CheckConstraint("length(name) >= 1", name="check_name_length"),
        nullable=False)
    parent_id = db.Column(
        db.Integer,
        db.ForeignKey('category.id'),
        db.CheckConstraint("parent_id IS NULL OR parent_id >= 1"))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id
        }


class Photo(db.Model):
    __tablename__ = 'photo'
    url = db.Column(
        db.Text(),
        db.CheckConstraint("url LIKE 'http://%' OR url LIKE 'https://%'", name="check_url_format"),
        primary_key=True)
    is_thumbnail = db.Column(
        db.Boolean,
        nullable=False)
    listing_id = db.Column(db.Integer, db.ForeignKey('listing.id'), nullable=False)


class ListingStatus(enum.Enum):
    ACTIVE = "active"
    SOLD = "sold"
    DELETED = "deleted"


class Listing(db.Model):
    __tablename__ = 'listing'
    id = db.Column(db.Integer, primary_key=True)
    seller_email = db.Column(db.Text, nullable=False)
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
        db.ForeignKey('category.id'),
        nullable=False)
    category = db.relationship('Category', backref='listings')
    status = db.Column(
        Enum(ListingStatus, name="listing_status"),
        nullable=False)
    photos = db.relationship('Photo', backref='listing')
    created_at = db.Column(
        db.Text(),
        nullable=False,
        default=lambda: datetime.now(pytz.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
    type = db.Column(db.String(50))
    __mapper_args__ = {
        "polymorphic_on": type,
        "polymorphic_identity": "listing",
    }
    # ne fonctionne pas
    #@validates('photos').      
    #def validate_photos(self, key, photos):
        #if not (1 <= len(photos) <= 12):
            #raise ValueError("Une annonce doit avoir entre 1 et 12 photos.")
        # Vérifier qu'il n'y a qu'une seule miniature
        #thumbnails = [p for p in photos if p.is_thumbnail]
        #if len(thumbnails) > 1:
            #raise ValueError("Une annonce ne peut avoir qu'une seule miniature.")
        # Si aucune miniature, définir la première automatiquement
        #if len(thumbnails) == 0 and photos:
            #photos[0].is_thumbnail = True
        #return photos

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
            'photos': [photo.url for photo in self.photos],
            'created_at': self.created_at
        }

    @validates('seller_email')
    def validate_seller_email(self, key, value):
        """
        Vérifie que l'adresse e-mail est conforme à RFC 5322 (ex: user@example.com).
        """
        try:
            valid = validate_email(value)  # Vérifie la syntaxe + normalise
            return valid.email  # retourne l’adresse normalisée
        except EmailNotValidError as e:
            raise ValueError(f"Adresse e-mail invalide : {e}")
    


class ListingWithTotals(db.Model):
    __tablename__ = 'listing_with_totals'
    id = db.Column(db.Integer, db.ForeignKey('listing.id'), primary_key=True)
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


class UploadedPhotos(db.Model):
    __tablename__ = 'uploaded_photos'
    url = db.Column(
        db.Text(),
        db.CheckConstraint("url LIKE 'http://%' OR url LIKE 'https://%'", name="check_url_format"),
        primary_key=True)
    mime_type = db.Column(
        db.Text,
        db.CheckConstraint("mime_type LIKE 'image/%' ", name="check_mime_type"))