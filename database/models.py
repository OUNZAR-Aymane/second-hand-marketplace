from database.database import db
import enum
from sqlalchemy import Enum
from sqlalchemy.orm import validates
from datetime import datetime
from email_validator import validate_email, EmailNotValidError
import pytz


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
