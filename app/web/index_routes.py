from .config import web_bp
from flask import render_template
from flask_login import login_required

@web_bp.route('/')
def index():
    return render_template('index.html')

@web_bp.route('/new_listing')
@login_required
def create_listing():
    return render_template('new_listing.html')