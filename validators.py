"""
Input validation utilities for SymptoCure
Provides comprehensive validation for security and data integrity
"""

import re
from functools import wraps
from flask import flash, redirect, url_for, request
import bleach

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

class Validator:
    """Comprehensive validation class"""
    
    # Regex patterns
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    USERNAME_PATTERN = re.compile(r'^[a-zA-Z0-9_]{3,20}$')
    PHONE_PATTERN = re.compile(r'^\+?1?\d{9,15}$')
    LICENSE_PATTERN = re.compile(r'^[A-Z0-9]{5,20}$')
    NAME_PATTERN = re.compile(r'^[a-zA-Z\s\'-]{2,50}$')
    
    # Allowed HTML tags for sanitization
    ALLOWED_TAGS = ['p', 'br', 'strong', 'em', 'u', 'ul', 'ol', 'li']
    ALLOWED_ATTRIBUTES = {}
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        if not email or not isinstance(email, str):
            raise ValidationError("Email is required")
        
        email = email.strip().lower()
        
        if len(email) > 254:
            raise ValidationError("Email is too long")
        
        if not Validator.EMAIL_PATTERN.match(email):
            raise ValidationError("Invalid email format")
        
        return email
    
    @staticmethod
    def validate_username(username):
        """Validate username format"""
        if not username or not isinstance(username, str):
            raise ValidationError("Username is required")
        
        username = username.strip()
        
        if len(username) < 3:
            raise ValidationError("Username must be at least 3 characters")
        
        if len(username) > 20:
            raise ValidationError("Username must be less than 20 characters")
        
        if not Validator.USERNAME_PATTERN.match(username):
            raise ValidationError("Username can only contain letters, numbers, and underscores")
        
        return username
    
    @staticmethod
    def validate_password(password, confirm_password=None):
        """Validate password strength"""
        if not password:
            raise ValidationError("Password is required")
        
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters")
        
        if len(password) > 128:
            raise ValidationError("Password is too long")
        
        # Check for at least one uppercase, one lowercase, and one digit
        if not re.search(r'[A-Z]', password):
            raise ValidationError("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', password):
            raise ValidationError("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', password):
            raise ValidationError("Password must contain at least one number")
        
        # Check for special characters (optional but recommended)
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError("Password must contain at least one special character (!@#$%^&*...)")
        
        # Check if passwords match
        if confirm_password is not None and password != confirm_password:
            raise ValidationError("Passwords do not match")
        
        return password
    
    @staticmethod
    def validate_name(name, field_name="Name"):
        """Validate name fields"""
        if not name or not isinstance(name, str):
            raise ValidationError(f"{field_name} is required")
        
        name = name.strip()
        
        if len(name) < 2:
            raise ValidationError(f"{field_name} must be at least 2 characters")
        
        if len(name) > 50:
            raise ValidationError(f"{field_name} must be less than 50 characters")
        
        if not Validator.NAME_PATTERN.match(name):
            raise ValidationError(f"{field_name} can only contain letters, spaces, hyphens, and apostrophes")
        
        return name
    
    @staticmethod
    def validate_phone(phone):
        """Validate phone number"""
        if not phone:
            return None  # Phone is optional
        
        phone = re.sub(r'\s+', '', phone)  # Remove spaces
        
        if not Validator.PHONE_PATTERN.match(phone):
            raise ValidationError("Invalid phone number format")
        
        return phone
    
    @staticmethod
    def validate_license_number(license_number):
        """Validate medical license number"""
        if not license_number or not isinstance(license_number, str):
            raise ValidationError("License number is required")
        
        license_number = license_number.strip().upper()
        
        if len(license_number) < 5:
            raise ValidationError("License number must be at least 5 characters")
        
        if len(license_number) > 20:
            raise ValidationError("License number must be less than 20 characters")
        
        if not Validator.LICENSE_PATTERN.match(license_number):
            raise ValidationError("License number can only contain letters and numbers")
        
        return license_number
    
    @staticmethod
    def validate_text_field(text, field_name="Field", min_length=1, max_length=500, required=True):
        """Validate general text fields"""
        if not text or not isinstance(text, str):
            if required:
                raise ValidationError(f"{field_name} is required")
            return None
        
        text = text.strip()
        
        if len(text) < min_length:
            raise ValidationError(f"{field_name} must be at least {min_length} characters")
        
        if len(text) > max_length:
            raise ValidationError(f"{field_name} must be less than {max_length} characters")
        
        return text
    
    @staticmethod
    def sanitize_html(html_content):
        """Sanitize HTML content to prevent XSS"""
        if not html_content:
            return ""
        
        return bleach.clean(
            html_content,
            tags=Validator.ALLOWED_TAGS,
            attributes=Validator.ALLOWED_ATTRIBUTES,
            strip=True
        )
    
    @staticmethod
    def validate_role(role):
        """Validate user role"""
        from db_models import ROLE_USER, ROLE_DOCTOR, ROLE_ADMIN
        
        valid_roles = [ROLE_USER, ROLE_DOCTOR, ROLE_ADMIN]
        
        if role not in valid_roles:
            raise ValidationError("Invalid role selected")
        
        return role
    
    @staticmethod
    def validate_symptoms(symptoms):
        """Validate symptom input"""
        if not symptoms:
            raise ValidationError("At least one symptom is required")
        
        if isinstance(symptoms, str):
            symptoms = [s.strip() for s in symptoms.split(',') if s.strip()]
        
        if not symptoms or len(symptoms) < 1:
            raise ValidationError("At least one symptom is required")
        
        if len(symptoms) > 20:
            raise ValidationError("Maximum 20 symptoms allowed")
        
        # Validate each symptom
        validated_symptoms = []
        for symptom in symptoms:
            if len(symptom) < 2:
                raise ValidationError(f"Symptom '{symptom}' is too short")
            if len(symptom) > 100:
                raise ValidationError(f"Symptom '{symptom}' is too long")
            # Remove any special characters except spaces and hyphens
            clean_symptom = re.sub(r'[^a-zA-Z0-9\s\-]', '', symptom)
            validated_symptoms.append(clean_symptom.lower())
        
        return validated_symptoms
    
    @staticmethod
    def validate_integer(value, field_name="Value", min_val=None, max_val=None):
        """Validate integer fields"""
        try:
            value = int(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{field_name} must be a valid number")
        
        if min_val is not None and value < min_val:
            raise ValidationError(f"{field_name} must be at least {min_val}")
        
        if max_val is not None and value > max_val:
            raise ValidationError(f"{field_name} must be at most {max_val}")
        
        return value


def validate_form_data(validation_rules):
    """
    Decorator for validating form data
    
    Usage:
    @validate_form_data({
        'email': Validator.validate_email,
        'username': Validator.validate_username,
        'password': lambda p: Validator.validate_password(p, request.form.get('confirm_password'))
    })
    def my_route():
        # Form data is already validated
        pass
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            errors = []
            
            for field, validator_func in validation_rules.items():
                try:
                    value = request.form.get(field)
                    if validator_func:
                        validator_func(value)
                except ValidationError as e:
                    errors.append(str(e))
            
            if errors:
                for error in errors:
                    flash(error, 'danger')
                return redirect(request.referrer or url_for('home'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def sanitize_input(data):
    """Sanitize user input to prevent XSS and injection attacks"""
    if isinstance(data, str):
        # Remove any HTML tags
        data = bleach.clean(data, tags=[], strip=True)
        # Escape special characters
        data = data.replace('<', '&lt;').replace('>', '&gt;')
        return data.strip()
    elif isinstance(data, dict):
        return {k: sanitize_input(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [sanitize_input(item) for item in data]
    return data
