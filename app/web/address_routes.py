from .config import web_bp
from flask import render_template

@web_bp.route('/')
def edit_address():
    return render_template('edit_address.html')