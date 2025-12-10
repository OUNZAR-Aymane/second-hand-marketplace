from .config import web_bp
from flask import render_template
from flask_login import login_required

@web_bp.route('/')
@login_required
def edit_address():
    return render_template('edit_address.html')