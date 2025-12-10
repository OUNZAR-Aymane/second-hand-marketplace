import requests
from .config import web_bp, BASE_URL
from flask import jsonify, render_template, request
from flask_login import current_user
from app.database.models import Category


@web_bp.route('/browse')
def browse():
    categories = Category.query.all()
    return render_template('browse.html', categories=categories, user=current_user if current_user.is_authenticated else None)


@web_bp.route('/browse/results', methods=['GET'])
def browse_get():
    q = request.args.get('q')
    category_id = request.args.get('category_id')

    def to_cents(val):
        try:
            return int(float(val) * 100)
        except (TypeError, ValueError):
            return None

    min_price_cents = to_cents(request.args.get('min_price'))
    max_price_cents = to_cents(request.args.get('max_price'))
    min_total_cents = to_cents(request.args.get('min_total'))
    max_total_cents = to_cents(request.args.get('max_total'))
    sort = request.args.get('sort')
    order = request.args.get('order')
    page = max(1, request.args.get('page', default=1, type=int))
    page_size = request.args.get('page_size', default=12, type=int)
    page_size = max(1, min(page_size, 50))

    params = {
        "q": q,
        "category_id": category_id,
        "min_price_cents": min_price_cents,
        "max_price_cents": max_price_cents,
        "min_total_cents": min_total_cents,
        "max_total_cents": max_total_cents,
        "sort": sort,
        "order": order,
        "page": page,
        "page_size": page_size,
    }

    response = requests.get(f"{BASE_URL}/api/browse/listings", params=params)
    data = response.json()

    total_items = data.get("total_items", 0)
    page = int(data.get("page", page))
    page_size = int(data.get("page_size", page_size))
    total_pages = (total_items + page_size - 1) // page_size if page_size else 0

    payload = {
        "items": data.get("items", []),
        "total_items": total_items,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }

    return jsonify(payload)



########for the browse button
@web_bp.route('/browse2')
def browse2():
    return render_template('browse2.html')

@web_bp.route('/browse2', methods=['POST'])
def browse_post2():
    q=request.form.get('q')
    category_id=request.form.get('category_id')
    min_price_cents=request.form.get('min_price_cents')
    max_price_cents=request.form.get('max_price_cents')
    min_total_cents=request.form.get('min_total_cents')
    max_total_cents=request.form.get('max_total_cents')
    sort=request.form.get('sort')
    order=request.form.get('order')
    page=request.form.get('page')
    page_size=request.form.get('page_size')

    response = requests.get(f"{BASE_URL}/api/browse/listings", params={
        "q": q,
        "category_id": category_id,
        "min_price_cents": min_price_cents,
        "max_price_cents": max_price_cents,
        "min_total_cents": min_total_cents,
        "max_total_cents": max_total_cents,
        "sort": sort,
        "order": order,
        "page": page if page else 1,
        "page_size": page_size
    })

    data = response.json()  

    items = data.get("items", [])
    total_items = data.get("total_items", 0)
    page = int(data.get("page", 1))
    page_size = int(data.get("page_size", 12))

    # total pages
    total_pages = (total_items + page_size - 1) // page_size

    return render_template(
        "browse_results2.html",
        items=items,
        total_items=total_items,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
