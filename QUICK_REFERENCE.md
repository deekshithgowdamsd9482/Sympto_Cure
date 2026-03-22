# SymptoCure - Quick Reference Guide
## Essential Commands & Code Snippets

---

## 🚀 Quick Commands

### Start Application
```bash
python app.py
```

### Database Operations
```bash
# Recreate database
python recreate_db.py

# Create migration
flask db migrate -m "Description"

# Apply migration
flask db upgrade
```

### Testing
```bash
# Run all tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific file
pytest tests/test_validators.py -v
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 📝 Common Code Patterns

### 1. Adding a New Route

```python
@app.route('/my-route', methods=['GET', 'POST'])
@login_required  # If authentication required
def my_route():
    if request.method == 'POST':
        # Handle form submission
        data = request.form.get('field_name')
        # Process data
        flash('Success!', 'success')
        return redirect(url_for('my_route'))
    
    return render_template('my_template.html')
```

### 2. Validating User Input

```python
from validators import Validator, ValidationError, sanitize_input

try:
    # Sanitize first
    email = sanitize_input(request.form.get('email', ''))
    
    # Then validate
    email = Validator.validate_email(email)
    
    # Use validated data
    user = User.query.filter_by(email=email).first()
    
except ValidationError as e:
    flash(str(e), 'danger')
    return redirect(url_for('form_page'))
```

### 3. Creating a Database Model

```python
class MyModel(db.Model):
    __tablename__ = 'my_table'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # Relationship
    user = db.relationship('User', backref='my_models')
    
    # Indexes
    __table_args__ = (
        db.Index('idx_name', 'name'),
    )
    
    def __repr__(self):
        return f'<MyModel {self.name}>'
```

### 4. Adding Role-Based Access

```python
from auth import admin_required, doctor_required

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    # Only admins can access
    pass

@app.route('/doctor/patients')
@login_required
@doctor_required
def doctor_patients():
    # Only approved doctors can access
    pass
```

### 5. Creating a Form Template

```html
{% extends "base.html" %}

{% block title %}My Page{% endblock %}

{% block content %}
<div class="container">
    <h1>My Form</h1>
    
    <form method="POST" action="{{ url_for('my_route') }}">
        <div class="mb-3">
            <label for="field" class="form-label">Field Name</label>
            <input type="text" class="form-control" id="field" 
                   name="field" required>
        </div>
        
        <button type="submit" class="btn btn-primary">Submit</button>
    </form>
</div>
{% endblock %}
```

---

## 🔐 Security Checklist

Before deploying any feature:

- [ ] All user inputs validated
- [ ] All inputs sanitized
- [ ] Authentication required where needed
- [ ] Role-based access control applied
- [ ] SQL injection prevented (use ORM)
- [ ] XSS prevented (sanitize HTML)
- [ ] CSRF tokens added (if using forms)
- [ ] Error messages don't leak sensitive info
- [ ] Passwords hashed (never stored plain text)
- [ ] HTTPS enforced in production

---

## 📊 Database Query Patterns

### Basic Queries
```python
# Get all
users = User.query.all()

# Get by ID
user = User.query.get(user_id)
# Or with 404
user = User.query.get_or_404(user_id)

# Filter
users = User.query.filter_by(role='doctor').all()

# Complex filter
users = User.query.filter(
    User.role == 'doctor',
    User.is_approved == True
).all()

# Order by
users = User.query.order_by(User.created_at.desc()).all()

# Limit
users = User.query.limit(10).all()

# Pagination
page = request.args.get('page', 1, type=int)
users = User.query.paginate(page=page, per_page=20)
```

### Joins
```python
# Eager loading (prevent N+1)
from sqlalchemy.orm import joinedload

predictions = Prediction.query.options(
    joinedload(Prediction.disease),
    joinedload(Prediction.user)
).all()

# Manual join
results = db.session.query(User, Prediction).join(
    Prediction, User.id == Prediction.user_id
).all()
```

### Aggregations
```python
from sqlalchemy import func

# Count
count = User.query.count()

# Group by
stats = db.session.query(
    User.role,
    func.count(User.id).label('count')
).group_by(User.role).all()

# Average
avg_confidence = db.session.query(
    func.avg(Prediction.confidence)
).scalar()
```

---

## 🎨 Frontend Patterns

### Flash Messages
```python
# In route
flash('Success message', 'success')
flash('Error message', 'danger')
flash('Warning message', 'warning')
flash('Info message', 'info')
```

```html
<!-- In template -->
{% with messages = get_flashed_messages(with_categories=true) %}
  {% if messages %}
    {% for category, message in messages %}
      <div class="alert alert-{{ category }} alert-dismissible fade show">
        {{ message }}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
      </div>
    {% endfor %}
  {% endif %}
{% endwith %}
```

### AJAX Request
```javascript
// POST request
fetch('/api/endpoint', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        key: 'value'
    })
})
.then(response => response.json())
.then(data => {
    console.log('Success:', data);
})
.catch(error => {
    console.error('Error:', error);
});

// GET request
fetch('/api/endpoint?param=value')
    .then(response => response.json())
    .then(data => console.log(data));
```

---

## 🐛 Debugging Tips

### Enable Debug Mode
```python
# app.py
app.config['DEBUG'] = True
```

### Print SQL Queries
```python
# config.py
SQLALCHEMY_ECHO = True
```

### Check Request Data
```python
print(f"Form data: {request.form}")
print(f"JSON data: {request.get_json()}")
print(f"Args: {request.args}")
print(f"Method: {request.method}")
```

### Database Inspection
```python
# In Python shell
from app import app, db
from db_models import User

with app.app_context():
    users = User.query.all()
    print(users)
```

---

## 📦 Useful Imports

```python
# Flask
from flask import (
    Flask, render_template, request, redirect, 
    url_for, flash, jsonify, session
)

# Database
from extensions import db, login_manager
from db_models import User, Prediction, Disease

# Authentication
from flask_login import (
    login_required, current_user, 
    login_user, logout_user
)

# Validation
from validators import (
    Validator, ValidationError, sanitize_input
)

# Date/Time
from datetime import datetime, timedelta

# Password hashing
from werkzeug.security import (
    generate_password_hash, check_password_hash
)

# SQL functions
from sqlalchemy import func
from sqlalchemy.orm import joinedload
```

---

## 🔧 Environment Variables

Create `.env` file:
```bash
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///symptocure.db
REDIS_HOST=localhost
REDIS_PORT=6379
DEBUG=True
```

Load in Python:
```python
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.environ.get('SECRET_KEY')
```

---

## 📱 Responsive Design Classes

```html
<!-- Bootstrap responsive utilities -->
<div class="d-none d-md-block">Hidden on mobile, visible on desktop</div>
<div class="d-md-none">Visible on mobile, hidden on desktop</div>

<!-- Grid -->
<div class="row">
    <div class="col-12 col-md-6 col-lg-4">
        <!-- Full width on mobile, half on tablet, third on desktop -->
    </div>
</div>

<!-- Spacing -->
<div class="mt-3 mt-md-5">More margin on desktop</div>
<div class="p-2 p-md-4">More padding on desktop</div>
```

---

## 🎯 Performance Tips

1. **Use pagination for large datasets**
```python
items = Model.query.paginate(page=page, per_page=20)
```

2. **Cache expensive queries**
```python
@cache.cached(timeout=300)
def expensive_query():
    return Model.query.all()
```

3. **Use eager loading**
```python
items = Model.query.options(joinedload(Model.relation)).all()
```

4. **Add database indexes**
```python
__table_args__ = (
    db.Index('idx_field', 'field_name'),
)
```

5. **Minimize database calls**
```python
# Bad - N queries
for item in items:
    print(item.relation.name)

# Good - 1 query
items = Model.query.options(joinedload(Model.relation)).all()
for item in items:
    print(item.relation.name)
```

---

## 📚 Resources

- **Flask Docs**: https://flask.palletsprojects.com/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **Bootstrap**: https://getbootstrap.com/
- **Font Awesome**: https://fontawesome.com/

---

**Keep this guide handy for quick reference!** 🚀
