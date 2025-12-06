import requests
from .config import web_bp, BASE_URL
from flask import render_template, request


@web_bp.route('/browse')
def browse():
    return render_template('browse.html')

@web_bp.route('/browse', methods=['POST'])
def browse_post():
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
        "browse_results.html",
        items=items,
        total_items=total_items,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
