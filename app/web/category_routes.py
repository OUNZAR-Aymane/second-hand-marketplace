from .config import BASE_URL, web_bp
from flask import render_template, request
from flask_login import login_required, current_user
from ..database.models import Listing, User, Category
import requests

@web_bp.route('/new_category')
def create_category():
    return render_template('create_category.html')

@web_bp.route('/new_category', methods=['POST'])
def category_post():
    # Normally only admin gets here
    name = request.form.get('category_name')
    parent_id = request.form.get('parent_id')
    response = requests.post(f"{BASE_URL}/api/categories", json={"name": name, "parent_id": parent_id}, headers={"X-User-Email": current_user.email})
    if response.status_code != 201:
        return "Error creating category", response.status_code
    return "category created succesfully", 201
    
