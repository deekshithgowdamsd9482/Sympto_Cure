from flask import Blueprint, render_template, redirect, url_for, request, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db, login_manager
from db_models import User, ROLE_USER, ROLE_DOCTOR, ROLE_ADMIN
from datetime import datetime
from functools import wraps

# Create blueprint
auth_bp = Blueprint('auth', __name__, template_folder='templates/auth')

@login_manager.user_loader
def load_user(user_id):
    from db_models import User  # Import here to avoid circular imports
    return User.query.get(int(user_id))

# Custom decorators for role-based access
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin_role():
            flash('You need admin privileges to access this page.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_doctor():
            flash('You need to be a doctor to access this page.', 'danger')
            return redirect(url_for('home'))
        if not current_user.is_approved:
            flash('Your doctor account is pending admin approval.', 'warning')
            return redirect(url_for('auth.pending_approval'))
        return f(*args, **kwargs)
    return decorated_function

def approved_user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.is_doctor() and not current_user.is_approved:
            flash('Your account is pending admin approval.', 'warning')
            return redirect(url_for('auth.pending_approval'))
        return f(*args, **kwargs)
    return decorated_function

# Login route with role selection
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        from validators import Validator, ValidationError, sanitize_input
        
        try:
            # Get and sanitize form data
            email = sanitize_input(request.form.get('email', ''))
            password = request.form.get('password', '')  # Don't sanitize passwords
            remember = True if request.form.get('remember') else False
            role = request.form.get('role', 'user')  # Get selected role
            
            # Validate email format
            email = Validator.validate_email(email)
            
            # Validate role
            role = Validator.validate_role(role)
            
            # Basic password check (not empty)
            if not password:
                raise ValidationError("Password is required")
            
            user = User.query.filter_by(email=email).first()
            
            if not user or not check_password_hash(user.password_hash, password):
                flash('Please check your login details and try again.', 'danger')
                return redirect(url_for('auth.login'))
            
            # Verify role matches
            if user.role != role:
                flash(f'This account is not registered as a {role}. Please select the correct login type.', 'danger')
                return redirect(url_for('auth.login'))
            
            # Check if doctor is approved
            if user.is_doctor() and not user.is_approved:
                flash('Your doctor account is pending admin approval. Please wait for approval.', 'warning')
                login_user(user, remember=remember)
                return redirect(url_for('auth.pending_approval'))
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            login_user(user, remember=remember)
            
            # Redirect based on role
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            if user.is_admin_role():
                return redirect(url_for('auth.admin_dashboard'))
            elif user.is_doctor():
                return redirect(url_for('auth.doctor_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        
        except ValidationError as e:
            flash(str(e), 'danger')
            return redirect(url_for('auth.login'))
        
    return render_template('login.html')

# Signup route with role selection
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        from validators import Validator, ValidationError, sanitize_input
        
        try:
            # Get and sanitize form data
            email = sanitize_input(request.form.get('email', ''))
            username = sanitize_input(request.form.get('username', ''))
            password = request.form.get('password', '')  # Don't sanitize passwords
            confirm_password = request.form.get('confirm_password', '')
            first_name = sanitize_input(request.form.get('first_name', ''))
            last_name = sanitize_input(request.form.get('last_name', ''))
            role = request.form.get('role', ROLE_USER)
            
            # Doctor-specific fields
            specialty = sanitize_input(request.form.get('specialty', ''))
            hospital = sanitize_input(request.form.get('hospital', ''))
            city = sanitize_input(request.form.get('city', ''))
            license_number = sanitize_input(request.form.get('license_number', ''))
            phone = sanitize_input(request.form.get('phone', ''))
            
            # Validate all fields
            email = Validator.validate_email(email)
            username = Validator.validate_username(username)
            password = Validator.validate_password(password, confirm_password)
            
            # Validate names if provided
            if first_name:
                first_name = Validator.validate_name(first_name, "First name")
            if last_name:
                last_name = Validator.validate_name(last_name, "Last name")
            
            # Validate role
            role = Validator.validate_role(role)
            
            # Doctor-specific validation
            if role == ROLE_DOCTOR:
                specialty = Validator.validate_text_field(specialty, "Specialty", min_length=2, max_length=100)
                hospital = Validator.validate_text_field(hospital, "Hospital", min_length=2, max_length=200)
                city = Validator.validate_text_field(city, "City", min_length=2, max_length=100)
                license_number = Validator.validate_license_number(license_number)
                
                if phone:
                    phone = Validator.validate_phone(phone)
            
            # Check if user exists
            if User.query.filter_by(email=email).first():
                flash('Email address already exists', 'danger')
                return redirect(url_for('auth.signup'))
                
            if User.query.filter_by(username=username).first():
                flash('Username already taken', 'danger')
                return redirect(url_for('auth.signup'))
            
            # Create new user
            new_user = User(
                email=email,
                username=username,
                password_hash=generate_password_hash(password, method='pbkdf2:sha256'),
                first_name=first_name,
                last_name=last_name,
                role=role
            )
            
            # Add doctor-specific fields
            if role == ROLE_DOCTOR:
                new_user.specialty = specialty
                new_user.hospital = hospital
                new_user.city = city
                new_user.license_number = license_number
                new_user.phone = phone
                new_user.is_approved = False  # Requires admin approval
            
            db.session.add(new_user)
            db.session.commit()
            
            if role == ROLE_DOCTOR:
                flash('Doctor account created! Please wait for admin approval before you can login.', 'info')
                return redirect(url_for('auth.login'))
            else:
                login_user(new_user)
                flash('Account created successfully!', 'success')
                return redirect(url_for('dashboard'))
        
        except ValidationError as e:
            flash(str(e), 'danger')
            return redirect(url_for('auth.signup'))
            
        except Exception as e:
            db.session.rollback()
            print(f"Error creating user: {e}")
            flash('An error occurred. Please try again.', 'danger')
            return redirect(url_for('auth.signup'))
        
    return render_template('signup.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))

# Pending approval page for doctors
@auth_bp.route('/pending-approval')
@login_required
def pending_approval():
    if not current_user.is_doctor():
        return redirect(url_for('dashboard'))
    if current_user.is_approved:
        return redirect(url_for('auth.doctor_dashboard'))
    return render_template('pending_approval.html')

# Admin Dashboard
@auth_bp.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    # Get pending doctor approvals
    pending_doctors = User.query.filter_by(role=ROLE_DOCTOR, is_approved=False).all()
    approved_doctors = User.query.filter_by(role=ROLE_DOCTOR, is_approved=True).all()
    all_users = User.query.filter_by(role=ROLE_USER).all()
    
    return render_template('admin_dashboard.html', 
                         pending_doctors=pending_doctors,
                         approved_doctors=approved_doctors,
                         all_users=all_users)

# Approve doctor
@auth_bp.route('/admin/approve-doctor/<int:doctor_id>', methods=['POST'])
@login_required
@admin_required
def approve_doctor(doctor_id):
    doctor = User.query.get_or_404(doctor_id)
    if doctor.role != ROLE_DOCTOR:
        flash('Invalid doctor account', 'danger')
        return redirect(url_for('auth.admin_dashboard'))
    
    doctor.is_approved = True
    doctor.approval_date = datetime.utcnow()
    db.session.commit()
    
    flash(f'Doctor {doctor.get_full_name()} has been approved!', 'success')
    return redirect(url_for('auth.admin_dashboard'))

# Reject/Remove doctor
@auth_bp.route('/admin/reject-doctor/<int:doctor_id>', methods=['POST'])
@login_required
@admin_required
def reject_doctor(doctor_id):
    doctor = User.query.get_or_404(doctor_id)
    if doctor.role != ROLE_DOCTOR:
        flash('Invalid doctor account', 'danger')
        return redirect(url_for('auth.admin_dashboard'))
    
    db.session.delete(doctor)
    db.session.commit()
    
    flash(f'Doctor {doctor.get_full_name()} has been rejected and removed.', 'info')
    return redirect(url_for('auth.admin_dashboard'))

# Doctor Dashboard
@auth_bp.route('/doctor/dashboard')
@login_required
@doctor_required
def doctor_dashboard():
    from db_models import Consultation, Prediction
    
    # Get consultations for this doctor
    consultations = Consultation.query.filter_by(doctor_id=current_user.id).order_by(Consultation.timestamp.desc()).all()
    
    return render_template('doctor_dashboard.html', consultations=consultations)

def init_auth(app):
    login_manager.init_app(app)
    app.register_blueprint(auth_bp, url_prefix='/auth')