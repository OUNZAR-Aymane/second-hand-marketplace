from flask import jsonify, request
from sqlalchemy import asc, desc
from ..database.models import Listing, ListingStatus, Category
from .config import api_bp

@api_bp.route('/browse/listings', methods=['GET'])
def browse_listings():
    q = request.args.get('q').lower() if request.args.get('q') else None
    category_id = request.args.get('category_id')
    min_price_cents = request.args.get('min_price_cents')
    max_price_cents = request.args.get('max_price_cents')
    min_total_cents = request.args.get('min_total_cents')
    max_total_cents = request.args.get('max_total_cents')
    sort = request.args.get('sort')
    order = request.args.get('order')
    page = request.args.get('page', type=int)
    page_size = request.args.get('page_size', type=int)
    listings_query = Listing.query.filter_by(status=ListingStatus.ACTIVE)
    if q:
        listings_query = listings_query.filter(Listing.title.like(f'%{q}%') | Listing.description.like(f'%{q}%'))
    if category_id:
        category = Category.query.get(category_id)
        child_ids = get_descendents_ids(category)
        listings_query = listings_query.filter(Listing.category_id.in_(child_ids))
    if min_price_cents:
        listings_query = listings_query.filter(Listing.price_cents >= int(min_price_cents))
    if max_price_cents:
        listings_query = listings_query.filter(Listing.price_cents <= int(max_price_cents))
    if min_total_cents:
        listings_query = listings_query.filter((Listing.price_cents + Listing.shipping_cents) >= int(min_total_cents))
    if max_total_cents:
        listings_query = listings_query.filter((Listing.price_cents + Listing.shipping_cents) <= int(max_total_cents))
    if sort in ['price', 'total']:
        if sort == 'price':
            sort_column = Listing.price_cents       
        else:
            sort_column = Listing.price_cents + Listing.shipping_cents
        if order == 'desc':
            listings_query = listings_query.order_by(desc(sort_column))
        else:
            listings_query = listings_query.order_by(asc(sort_column))
    else:
        listings_query = listings_query.order_by(asc(Listing.id))
    if page and page_size:
        listings_paginated = listings_query.paginate(page=page, per_page=page_size, error_out=False)
        listings = listings_paginated.items
        total_items = listings_paginated.total
    else:
        listings = listings_query.all()
        total_items = len(listings)
    listings_dicts = []
    for listing in listings:
        listing_dict = listing.to_dict_with_totals()
        listings_dicts.append(listing_dict)
    return jsonify({'items': listings_dicts, 'total_items': total_items, 'page': page, 'page_size': page_size}), 200

def get_descendents_ids(category):
    ids = [category.id]
    children = Category.query.filter_by(parent_id=category.id).all()
    if children:
        for child in children:
            ids.extend(get_descendents_ids(child))
    return ids