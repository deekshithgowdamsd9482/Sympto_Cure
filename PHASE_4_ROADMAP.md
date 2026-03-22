# Phase 4: Performance Optimization & Testing
## Implementation Roadmap

---

## Overview
This phase focuses on optimizing application performance, implementing comprehensive testing, and ensuring production readiness.

---

## 🎯 Goals
1. Optimize database queries and indexing
2. Implement caching strategies
3. Add comprehensive testing suite
4. Performance monitoring and profiling
5. Security hardening
6. Production deployment preparation

---

## 📋 Features to Implement

### 1. Database Optimization

#### Add Database Indexes

```python
# Add to db_models.py

class User(db.Model):
    # ... existing fields ...
    
    # Add indexes
    __table_args__ = (
        db.Index('idx_user_email', 'email'),
        db.Index('idx_user_role', 'role'),
        db.Index('idx_user_created', 'created_at'),
        db.Index('idx_user_last_login', 'last_login'),
    )


class Prediction(db.Model):
    # ... existing fields ...
    
    __table_args__ = (
        db.Index('idx_prediction_user', 'user_id'),
        db.Index('idx_prediction_disease', 'disease_id'),
        db.Index('idx_prediction_timestamp', 'timestamp'),
        db.Index('idx_prediction_user_timestamp', 'user_id', 'timestamp'),
    )


class Consultation(db.Model):
    # ... existing fields ...
    
    __table_args__ = (
        db.Index('idx_consultation_doctor', 'doctor_id'),
        db.Index('idx_consultation_patient', 'user_id'),
        db.Index('idx_consultation_timestamp', 'timestamp'),
    )
```

#### Query Optimization

```python
# Use eager loading to prevent N+1 queries
from sqlalchemy.orm import joinedload

# Bad - N+1 query problem
predictions = Prediction.query.filter_by(user_id=user_id).all()
for pred in predictions:
    disease_name = pred.disease.name  # Triggers additional query

# Good - Eager loading
predictions = Prediction.query.options(
    joinedload(Prediction.disease)
).filter_by(user_id=user_id).all()

# Use pagination for large datasets
from flask import request

page = request.args.get('page', 1, type=int)
per_page = 20

predictions = Prediction.query.filter_by(
    user_id=current_user.id
).order_by(
    Prediction.timestamp.desc()
).paginate(
    page=page,
    per_page=per_page,
    error_out=False
)
```

---

### 2. Caching Implementation

#### Install Redis and Flask-Caching

```bash
pip install redis flask-caching
```

#### Configure Caching

```python
# config.py
class Config:
    # ... existing config ...
    
    # Cache configuration
    CACHE_TYPE = 'redis'
    CACHE_REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
    CACHE_REDIS_PORT = int(os.environ.get('REDIS_PORT', 6379))
    CACHE_REDIS_DB = 0
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes
    
    # Alternative: Simple cache for development
    # CACHE_TYPE = 'simple'
```

#### Initialize Cache

```python
# app.py
from flask_caching import Cache

cache = Cache()

# Initialize in create_app or after app creation
cache.init_app(app)
```

#### Use Caching

```python
# Cache expensive queries
@app.route('/api/symptoms')
@cache.cached(timeout=3600)  # Cache for 1 hour
def get_symptoms():
    symptoms = [s.symptom_name for s in CategorizedSymptom.query.all()]
    return jsonify(symptoms)


# Cache with dynamic keys
@app.route('/api/disease/<int:disease_id>')
@cache.cached(timeout=1800, key_prefix='disease_%s')
def get_disease(disease_id):
    disease = Disease.query.get_or_404(disease_id)
    return jsonify({
        'name': disease.name,
        'description': disease.description
    })


# Invalidate cache when data changes
@app.route('/admin/disease/<int:disease_id>/update', methods=['POST'])
@login_required
@admin_required
def update_disease(disease_id):
    # Update disease
    disease = Disease.query.get_or_404(disease_id)
    disease.description = request.form.get('description')
    db.session.commit()
    
    # Invalidate cache
    cache.delete(f'disease_{disease_id}')
    
    flash('Disease updated!', 'success')
    return redirect(url_for('admin_dashboard'))
```

---

### 3. Comprehensive Testing

#### Install Testing Libraries

```bash
pip install pytest pytest-cov pytest-flask faker
```

#### Test Configuration

```python
# tests/conftest.py
import pytest
from app import app as flask_app
from extensions import db
from db_models import User, Disease, Prediction

@pytest.fixture
def app():
    """Create application for testing"""
    flask_app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False
    })
    
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner"""
    return app.test_cli_runner()


@pytest.fixture
def auth_user(app):
    """Create authenticated user"""
    from werkzeug.security import generate_password_hash
    
    user = User(
        email='test@example.com',
        username='testuser',
        password_hash=generate_password_hash('TestPass123!'),
        role='user'
    )
    db.session.add(user)
    db.session.commit()
    return user
```

#### Unit Tests

```python
# tests/test_validators.py
import pytest
from validators import Validator, ValidationError

class TestEmailValidation:
    def test_valid_email(self):
        email = Validator.validate_email('user@example.com')
        assert email == 'user@example.com'
    
    def test_invalid_email_format(self):
        with pytest.raises(ValidationError):
            Validator.validate_email('invalid-email')
    
    def test_email_too_long(self):
        long_email = 'a' * 250 + '@example.com'
        with pytest.raises(ValidationError):
            Validator.validate_email(long_email)


class TestPasswordValidation:
    def test_valid_password(self):
        password = Validator.validate_password('MyP@ssw0rd', 'MyP@ssw0rd')
        assert password == 'MyP@ssw0rd'
    
    def test_password_too_short(self):
        with pytest.raises(ValidationError):
            Validator.validate_password('Pass1!', 'Pass1!')
    
    def test_password_no_uppercase(self):
        with pytest.raises(ValidationError):
            Validator.validate_password('password123!', 'password123!')
    
    def test_passwords_dont_match(self):
        with pytest.raises(ValidationError):
            Validator.validate_password('MyP@ssw0rd', 'Different123!')
```

#### Integration Tests

```python
# tests/test_auth.py
import pytest
from flask import session

class TestAuthentication:
    def test_signup_success(self, client):
        response = client.post('/auth/signup', data={
            'email': 'newuser@example.com',
            'username': 'newuser',
            'password': 'NewPass123!',
            'confirm_password': 'NewPass123!',
            'role': 'user'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Account created successfully' in response.data
    
    def test_signup_duplicate_email(self, client, auth_user):
        response = client.post('/auth/signup', data={
            'email': 'test@example.com',  # Already exists
            'username': 'anotheruser',
            'password': 'NewPass123!',
            'confirm_password': 'NewPass123!',
            'role': 'user'
        }, follow_redirects=True)
        
        assert b'Email address already exists' in response.data
    
    def test_login_success(self, client, auth_user):
        response = client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'role': 'user'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        # Check if user is logged in
        with client.session_transaction() as sess:
            assert '_user_id' in sess
    
    def test_login_wrong_password(self, client, auth_user):
        response = client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'WrongPassword',
            'role': 'user'
        }, follow_redirects=True)
        
        assert b'Please check your login details' in response.data
```

#### API Tests

```python
# tests/test_api.py
import pytest
import json

class TestPredictionAPI:
    def test_predict_with_valid_symptoms(self, client, auth_user):
        # Login first
        client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'role': 'user'
        })
        
        response = client.post('/predict', 
            data=json.dumps({
                'symptoms': ['headache', 'fever', 'cough', 'fatigue']
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'disease' in data
        assert 'confidence' in data
    
    def test_predict_insufficient_symptoms(self, client, auth_user):
        client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'role': 'user'
        })
        
        response = client.post('/predict',
            data=json.dumps({
                'symptoms': ['headache']  # Only 1 symptom
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
```

#### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_validators.py

# Run with verbose output
pytest -v
```

---

### 4. Performance Monitoring

#### Install Monitoring Tools

```bash
pip install flask-profiler py-spy
```

#### Configure Profiler

```python
# app.py
from flask_profiler import Profiler

app.config['flask_profiler'] = {
    'enabled': app.config['DEBUG'],
    'storage': {
        'engine': 'sqlite',
        'FILE': 'profiler.db'
    },
    'basicAuth': {
        'enabled': True,
        'username': 'admin',
        'password': 'admin'
    },
    'ignore': [
        '^/static/.*'
    ]
}

profiler = Profiler()
profiler.init_app(app)

# Access profiler at: http://localhost:5001/flask-profiler/
```

#### Add Response Time Logging

```python
# app.py
import time
from flask import g

@app.before_request
def before_request():
    g.start_time = time.time()

@app.after_request
def after_request(response):
    if hasattr(g, 'start_time'):
        elapsed = time.time() - g.start_time
        response.headers['X-Response-Time'] = f'{elapsed:.3f}s'
        
        # Log slow requests
        if elapsed > 1.0:  # Slower than 1 second
            app.logger.warning(
                f'Slow request: {request.path} took {elapsed:.3f}s'
            )
    
    return response
```

---

### 5. Security Hardening

#### Add Security Headers

```python
# app.py
from flask_talisman import Talisman

# Force HTTPS and add security headers
talisman = Talisman(
    app,
    force_https=True,
    strict_transport_security=True,
    content_security_policy={
        'default-src': "'self'",
        'script-src': ["'self'", "'unsafe-inline'", 'cdn.jsdelivr.net'],
        'style-src': ["'self'", "'unsafe-inline'", 'cdn.jsdelivr.net'],
        'img-src': ["'self'", 'data:', 'https:'],
    }
)
```

#### Rate Limiting

```bash
pip install flask-limiter
```

```python
# app.py
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="redis://localhost:6379"
)

# Apply to specific routes
@app.route('/auth/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    # ... login logic ...
    pass

@app.route('/predict', methods=['POST'])
@limiter.limit("20 per hour")
@login_required
def predict():
    # ... prediction logic ...
    pass
```

---

### 6. Production Deployment

#### Environment Configuration

```python
# config.py
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///symptocure.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    
    # Production-specific settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
```

#### Gunicorn Configuration

```bash
pip install gunicorn
```

```python
# gunicorn_config.py
import multiprocessing

bind = "0.0.0.0:5001"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Logging
accesslog = "logs/access.log"
errorlog = "logs/error.log"
loglevel = "info"

# Process naming
proc_name = "symptocure"

# Server mechanics
daemon = False
pidfile = "symptocure.pid"
```

#### Run with Gunicorn

```bash
gunicorn -c gunicorn_config.py app:app
```

#### Docker Configuration

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 5001

# Run with gunicorn
CMD ["gunicorn", "-c", "gunicorn_config.py", "app:app"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5001:5001"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/symptocure
      - REDIS_HOST=redis
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=symptocure
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

---

## 📊 Performance Benchmarks

### Target Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Page Load Time | < 2s | TBD |
| API Response Time | < 500ms | TBD |
| Database Query Time | < 100ms | TBD |
| Prediction Time | < 1s | TBD |
| Concurrent Users | 100+ | TBD |

### Load Testing

```bash
pip install locust
```

```python
# locustfile.py
from locust import HttpUser, task, between

class SymptoCureUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Login before starting tasks"""
        self.client.post("/auth/login", data={
            "email": "test@example.com",
            "password": "TestPass123!",
            "role": "user"
        })
    
    @task(3)
    def view_dashboard(self):
        self.client.get("/dashboard")
    
    @task(2)
    def view_predict_page(self):
        self.client.get("/predict")
    
    @task(1)
    def make_prediction(self):
        self.client.post("/predict", json={
            "symptoms": ["headache", "fever", "cough", "fatigue"]
        })
```

Run load test:
```bash
locust -f locustfile.py --host=http://localhost:5001
```

---

## ✅ Testing Checklist

- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] API tests pass
- [ ] Load testing completed
- [ ] Security scan completed
- [ ] Performance benchmarks met
- [ ] Database indexes created
- [ ] Caching implemented
- [ ] Rate limiting configured
- [ ] Production config ready
- [ ] Docker setup tested
- [ ] Documentation updated

---

## 📚 Dependencies

```txt
# Add to requirements.txt
redis>=5.0.0
flask-caching>=2.1.0
pytest>=7.4.0
pytest-cov>=4.1.0
pytest-flask>=1.2.0
faker>=19.0.0
gunicorn>=21.2.0
flask-profiler>=1.8.1
flask-talisman>=1.1.0
flask-limiter>=3.5.0
locust>=2.17.0
```

---

**Estimated Time**: 4-5 days  
**Difficulty**: High  
**Dependencies**: All previous phases completed
