from .config import BASE_URL, web_bp
from flask import render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from ..database.models import Listing, User, Category
import requests

@web_bp.route('/see_config')
@login_required
def see_config():
    config = requests.get(f"{BASE_URL}/api/config/buyer-protection", headers={"X-User-Email": current_user.email}).json()
    return render_template("config.html", config=config)

@web_bp.route('/edit_config')
@login_required
def edit_config():
    return render_template("edit_config.html")

@web_bp.route('/edit_config', methods=['POST'])
@login_required
def edit_config_put():
    ratio_percent = float(request.form.get('ratio_percent'))
    bias_cents = int(request.form.get('bias_cents'))
    response = requests.put(f"{BASE_URL}/api/config/buyer-protection", json={"ratio_percent": ratio_percent, "bias_cents": bias_cents}, headers={"X-User-Email": current_user.email})
    if response.status_code != 200:
        flash("Error when updating config", 'danger')
        return redirect(url_for('web.edit_config'))
    flash("Config updated successfully", 'success')
    return redirect(url_for('web.see_config'))