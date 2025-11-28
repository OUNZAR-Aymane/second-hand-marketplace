from .config import web_bp, BASE_URL
import requests
from flask_login import login_user, login_required, current_user, logout_user
from flask import render_template, request, redirect, url_for, flash
from ..database.database import db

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