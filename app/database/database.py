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
    u1 = User.query.filter_by(email="admin@imt.test").first()
    if not u1:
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
    cat_shoes = Category(name="Shoes", parent_id=None)
    db.session.add(cat_shoes)
    db.session.flush()
    cat_boots = Category(name="Boots", parent_id=cat_shoes.id)
    cat_sneakers = Category(name="Sneakers", parent_id=cat_shoes.id)
    cat_tops = Category(name="Tops", parent_id=None)

    db.session.add_all([cat_boots, cat_sneakers, cat_tops])
    db.session.flush()

    # ----------------------
    # LISTINGS
    # ----------------------
    listing_boot_1 = Listing(
        seller_id=u1.id,
        title="Boot",
        description="A sturdy pair of boots.",
        price_cents=1500,
        shipping_cents=300,
        category_id=cat_boots.id,
        status=ListingStatus.ACTIVE
    )

    listing_boot_2 = Listing(
        seller_id=u1.id,
        title="Another Boot",
        description="You'll like it for sure.",
        price_cents=1550,
        shipping_cents=400,
        category_id=cat_boots.id,
        status=ListingStatus.ACTIVE
    )

    listing_sneaker = Listing(
        seller_id=u1.id,
        title="sneaker",
        description="A sporty sneaker.",
        price_cents=2500,
        shipping_cents=400,
        category_id=cat_sneakers.id,
        status=ListingStatus.ACTIVE
    )

    listing_tshirt = Listing(
        seller_id=u1.id,
        title="t-shirt",
        description="A comfortable cotton t-shirt.",
        price_cents=2500,
        shipping_cents=400,
        category_id=cat_tops.id,
        status=ListingStatus.ACTIVE
    )

    db.session.add_all([listing_boot_1, listing_boot_2, listing_sneaker, listing_tshirt])
    db.session.flush()

    # ----------------------
    # PHOTOS
    # ----------------------
    photo_boot_1 = Photo(
        url="https://swinginshoes.com/wp-content/uploads/2023/01/vintagesample.png",
        is_thumbnail=True,
        listing_id=listing_boot_1.id
    )

    photo_boot_2 = Photo(
        url="https://www.ridersxoxo.com/cdn/shop/products/SqbfxYtA_800x.jpg?v=1581041112",
        is_thumbnail=True,
        listing_id=listing_boot_2.id,
    )

    photo_boot_2_extra = Photo(
        url="https://i.ebayimg.com/images/g/BLIAAOSwMwximNfZ/s-l500.jpg",
        is_thumbnail=False,
        listing_id=listing_boot_2.id,
    )

    photo_sneaker = Photo(
        url="https://sothebys-com.brightspotcdn.com/dims4/default/8552506/2147483647/strip/true/crop/663x576+0+0/resize/684x594!/quality/90/?url=http%3A%2F%2Fsothebys-brightspot.s3.amazonaws.com%2Fdotcom%2F48%2Ff5%2F50f7ce56440598d5f02c1de64fa5%2Fsothebys-md.brightspotcdn.jpg",
        is_thumbnail=True,
        listing_id=listing_sneaker.id
    )

    photo_tshirt = Photo(
        url="https://lh4.googleusercontent.com/proxy/yq85lxdA2sucNEPVMDX8D_F59RovcXJBCAis8vXtfBwFUshKVQUDPvtn5eU9Ftv9TaxKyzS_KozLYwK9jk7f8FjPfFEmaFTOEAhQjWXnoj1T05c95UxThmavvimvusE7ZOiLVy0Brt1MlZsuvaDXPVnx",
        is_thumbnail=True,
        listing_id=listing_tshirt.id
    )

    db.session.add_all([photo_boot_1, photo_boot_2, photo_boot_2_extra, photo_sneaker, photo_tshirt])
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


    #db.drop_all()  # Drop all tables first (for testing)
    db.create_all()  # Then recreate them
