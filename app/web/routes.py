from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, login_required, current_user, logout_user
from ..database.models import User
from werkzeug.security import check_password_hash
from ..database.database import db
import requests
web_bp = Blueprint('web', __name__)

BASE_URL = "http://localhost:5000"

@web_bp.route('/')
def index():
    return render_template('index.html')


@web_bp.route('/profile')
@login_required
def profile():
    if current_user.is_authenticated:
        return render_template('profile.html',  email=current_user.email)
    else:
        return redirect(url_for('web.login'))


@web_bp.route('/login')
def login():
    return render_template('login.html')

@web_bp.route('/login', methods=['POST'])
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    remember = True if request.form.get('remember') else False

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password, password):
        flash('Please check your login details and try again.')
        return redirect(url_for('web.login')) 
    login_user(user, remember=remember)
    return redirect(url_for('web.profile'))

@web_bp.route('/signup')
def signup():
    return render_template('signup.html')

@web_bp.route('/signup', methods=['POST'])
def signup_post():

    email = request.form.get('email')
    password = request.form.get('password')

    response = requests.post(f"{BASE_URL}/api/users", json={"email": email, "password": password})
        
    if response.status_code == 400:
        flash('Invalid or missing email or password.')
        return redirect(url_for('web.signup'))

    if response.status_code == 409:
        flash('Email address already exists.')
        return redirect(url_for('web.signup'))
    
    if response.status_code == 500:
        flash('Error creating user. Please try again.')
        return redirect(url_for('web.signup'))

    return redirect(url_for('web.login'))

@web_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('web.index'))

@web_bp.route('/new_listing')
@login_required
def create_listing():
    return render_template('new_listing.html')