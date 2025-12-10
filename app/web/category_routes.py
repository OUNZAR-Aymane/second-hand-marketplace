from .config import BASE_URL, web_bp
from flask import render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from ..database.models import Listing, User, Category
import requests

@web_bp.route('/new_category')
@login_required
def create_category():
    return render_template('create_category.html')

@web_bp.route('/new_category', methods=['POST'])
@login_required
def category_post():
    # Normally only admin gets here
    name = request.form.get('category_name')
    parent_id = request.form.get('parent_id')
    response = requests.post(f"{BASE_URL}/api/categories", json={"name": name, "parent_id": parent_id}, headers={"X-User-Email": current_user.email})
    if response.status_code != 201:
        flash("Error when creating category", 'danger')
        return redirect(url_for('web.create_category'))
    flash("Category created successfully", 'success')
    return redirect(url_for('web.create_category'))

@web_bp.route('/delete_category')
@login_required
def delete_category():
    categories = requests.get(f"{BASE_URL}/api/categories", headers={"X-User-Email": current_user.email}).json()
    return render_template('delete_category.html', categories=categories)

@web_bp.route('/delete_category', methods=['POST'])
@login_required
def delete_category_post():
    category_id = request.form.get('category_id')
    response = requests.delete(f"{BASE_URL}/api/categories/{category_id}", headers={"X-User-Email": current_user.email})
    if response.status_code != 204:
        flash("Error when suppressing category, make sure it doesnt have any listing or child", 'danger')
        return redirect(url_for('web.delete_category'))
    flash("Category deleted successfully", 'success')
    return redirect(url_for('web.delete_category'))