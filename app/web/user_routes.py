from .config import BASE_URL, web_bp
from flask import render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from ..database.models import Listing, User, Category
import requests

@web_bp.route('/delete_user')
@login_required
def delete_user():
    Users_emails = [user.email for user in User.query.filter_by(is_deleted=False).all()]
    Users_emails.remove(current_user.email)
    return render_template('delete_user.html', Users_emails=Users_emails)

@web_bp.route('/delete_user', methods=['POST'])
@login_required
def delete_user_post():
    # Normally only admin gets here
    email_to_delete = request.form.get('email_to_delete')
    response = requests.delete(f"{BASE_URL}/api/users/{email_to_delete}", headers={"X-User-Email": current_user.email})
    if response.status_code != 204:
        flash("Error when deleting user", 'danger')
        return redirect(url_for('web.delete_user'))
    flash("User deleted successfully", 'success')
    return redirect(url_for('web.delete_user'))