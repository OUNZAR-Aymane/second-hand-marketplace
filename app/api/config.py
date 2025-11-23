from flask import Blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')
ADMIN_EMAIL = 'admin@imt.test'

def round_half_up(x):
    if x%1<0.5:
        return int(x)
    return int(x) + 1