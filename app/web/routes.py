from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, login_required, current_user, logout_user
from ..database.models import User
from werkzeug.security import generate_password_hash, check_password_hash
from ..database.database import db

web_bp = Blueprint('web', __name__)

@web_bp.route('/')
def index():
    return render_template('index.html')


@web_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html',  email=current_user.email)


@web_bp.route('/login')
def login():
    return render_template('login.html')

@web_bp.route('/login', methods=['POST'])
def login_post():
    # login code goes here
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

    user = User.query.filter_by(email=email).first() 

    if user:
        flash('Email address already exists') 
        return redirect(url_for('web.signup'))

    new_user = User(email=email, password=generate_password_hash(password))

    # add the new user to the database
    db.session.add(new_user)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
    return redirect(url_for('web.login'))

@web_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('web.index'))

