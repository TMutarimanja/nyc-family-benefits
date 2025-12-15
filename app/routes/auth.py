"""Authentication routes for the application."""
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from ..models import User
from .. import db

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    """Handle user registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        family_name = request.form.get('family_name', '').strip()
        zip_code = request.form.get('zip_code', '').strip()
        neighborhood = request.form.get('neighborhood', '').strip()
        
        # Validation
        errors = []
        
        if not email or '@' not in email:
            errors.append('Please enter a valid email address.')
        
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        
        if password != confirm_password:
            errors.append('Passwords do not match.')
        
        if not family_name:
            errors.append('Please enter your family name.')
        
        if not zip_code or len(zip_code) != 5:
            errors.append('Please enter a valid 5-digit ZIP code.')
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            errors.append('An account with this email already exists.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('auth/signup.html', 
                                   email=email, 
                                   family_name=family_name,
                                   zip_code=zip_code,
                                   neighborhood=neighborhood)
        
        # Create new user
        user = User(
            email=email,
            family_name=family_name,
            zip_code=zip_code,
            neighborhood=neighborhood
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Log in the new user
        login_user(user)
        flash('Welcome! Your account has been created.', 'success')
        
        # Redirect to profile setup
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user, remember=bool(remember))
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            flash(f'Welcome back, {user.family_name}!', 'success')
            
            # Redirect to next page or home
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.home'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Handle user logout."""
    logout_user()
    flash('You have been signed out.', 'info')
    return redirect(url_for('main.home'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Handle user profile editing."""
    if request.method == 'POST':
        # Update profile fields
        current_user.family_name = request.form.get('family_name', '').strip()
        current_user.neighborhood = request.form.get('neighborhood', '').strip()
        current_user.zip_code = request.form.get('zip_code', '').strip()
        current_user.bio = request.form.get('bio', '').strip()
        
        # Child info
        current_user.child_ages = request.form.get('child_ages', '').strip()
        current_user.child_status = request.form.get('child_status', '').strip()
        
        # Availability (multiple checkboxes)
        availability = request.form.getlist('availability')
        current_user.availability = ','.join(availability) if availability else ''
        
        # Co-op interest
        current_user.looking_for_coop = request.form.get('looking_for_coop') == 'on'
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        
        # If they just enabled co-op, redirect to matches
        if current_user.looking_for_coop:
            return redirect(url_for('coop.matches'))
        
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/profile.html', user=current_user)
