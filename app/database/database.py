from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


def init_database():
    db.drop_all()  # Drop all tables first (for testing)
    db.create_all()  # Then recreate them
    populate_database()

def populate_database():
    """
    Populates the database with consistent fake test data.
    """
    from .models import (
    User, Address, Category, Listing, Photo, ListingStatus,
    Purchase, PurchaseStatus, CreditTxn, CreditTxnType,
    BuyerProtectionConfig
)

    # ----------------------
    # USERS
    # ----------------------
    u1 = User(email="admin@imt.test", credits_cents=5000, password=generate_password_hash("adminpass"))

    db.session.add(u1)
    db.session.flush()  # assigns IDs

    # ----------------------
    # ADDRESSES
    # ----------------------
    addr1 = Address(
        user_id=u1.id,
        line1="123 Main St",
        line2=None,
        city="Paris",
        postal_code="75001"
    )

    db.session.add(addr1)
    db.session.flush()

    # ----------------------
    # CATEGORIES
    # ----------------------
    cat_shoes = Category(name="shoes", parent_id=None)
    cat_tops = Category(name="tops", parent_id=None)

    db.session.add_all([cat_shoes, cat_tops])
    db.session.flush()

    # ----------------------
    # LISTINGS
    # ----------------------
    listing1 = Listing(
        seller_id=u1.id,
        title="Boot",
        description="A sturdy pair of boots.",
        price_cents=1500,
        shipping_cents=300,
        category_id=cat_shoes.id,
        status=ListingStatus.ACTIVE
    )

    listing2 = Listing(
        seller_id=u1.id,
        title="sneaker",
        description="A sporty sneaker.",
        price_cents=2500,
        shipping_cents=400,
        category_id=cat_shoes.id,
        status=ListingStatus.ACTIVE
    )

    listing3 = Listing(
        seller_id=u1.id,
        title="t-shirt",
        description="A comfortable cotton t-shirt.",
        price_cents=2500,
        shipping_cents=400,
        category_id=cat_tops.id,
        status=ListingStatus.ACTIVE
    )

    db.session.add_all([listing1, listing2, listing3])
    db.session.flush()

    # ----------------------
    # PHOTOS
    # ----------------------
    photo1 = Photo(
        url="https://swinginshoes.com/wp-content/uploads/2023/01/vintagesample.png",
        is_thumbnail=True,
        listing_id=listing1.id
    )

    photo2 = Photo(
        url="https://sothebys-com.brightspotcdn.com/dims4/default/8552506/2147483647/strip/true/crop/663x576+0+0/resize/684x594!/quality/90/?url=http%3A%2F%2Fsothebys-brightspot.s3.amazonaws.com%2Fdotcom%2F48%2Ff5%2F50f7ce56440598d5f02c1de64fa5%2Fsothebys-md.brightspotcdn.jpg",
        is_thumbnail=True,
        listing_id=listing2.id
    )

    photo3 = Photo(
        url="https://lh4.googleusercontent.com/proxy/yq85lxdA2sucNEPVMDX8D_F59RovcXJBCAis8vXtfBwFUshKVQUDPvtn5eU9Ftv9TaxKyzS_KozLYwK9jk7f8FjPfFEmaFTOEAhQjWXnoj1T05c95UxThmavvimvusE7ZOiLVy0Brt1MlZsuvaDXPVnx",
        is_thumbnail=True,
        listing_id=listing3.id
    )

    db.session.add_all([photo1, photo2, photo3])
    db.session.flush()

    # ----------------------
    # BUYER PROTECTION CONFIG
    # ----------------------
    cfg = BuyerProtectionConfig(
        ratio_percent=0.05,
        bias_cents=30
    )
    db.session.add(cfg)
    db.session.flush()

    # ----------------------
    # COMMIT ALL
    # ----------------------
    db.session.commit()
    print("Database populated successfully.")


