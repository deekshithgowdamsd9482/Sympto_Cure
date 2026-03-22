"""
SQLAlchemy Database Models for SymptoCure
Handles predictions logging, user management, and disease data
"""
from datetime import datetime
from sqlalchemy import func
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

# Role Constants
ROLE_USER = 'user'
ROLE_DOCTOR = 'doctor'
ROLE_ADMIN = 'admin'

# User Model
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default=ROLE_USER, nullable=False)  # user, doctor, admin
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    predictions = db.relationship('Prediction', backref='user', lazy=True)
    
    # Doctor-specific fields (only used if role='doctor')
    specialty = db.Column(db.String(100), nullable=True)
    hospital = db.Column(db.String(200), nullable=True)
    city = db.Column(db.String(100), nullable=True)
    license_number = db.Column(db.String(100), nullable=True)
    is_approved = db.Column(db.Boolean, default=False)  # Requires admin approval
    approval_date = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}" if self.first_name and self.last_name else self.username
    
    def is_doctor(self):
        return self.role == ROLE_DOCTOR
    
    def is_user_role(self):
        return self.role == ROLE_USER
    
    def is_admin_role(self):
        return self.role == ROLE_ADMIN or self.is_admin
    
    def can_access_predictions(self):
        """Check if user can access prediction features"""
        if self.role == ROLE_USER:
            return True
        if self.role == ROLE_DOCTOR:
            return self.is_approved
        return True  # Admins can access everything
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

# Disease Model
class Disease(db.Model):
    __tablename__ = 'diseases'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True, index=True)
    description = db.Column(db.Text, nullable=True)
    symptoms = db.Column(db.Text, nullable=False)
    medicines = db.Column(db.Text, nullable=False)
    precautions = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(50), default='moderate')
    category = db.Column(db.String(100), index=True)
    predictions = db.relationship('Prediction', backref='disease_ref', lazy=True)

    def to_dict(self, include_related=True):
        result = {
            'id': self.id,
            'name': self.name,
            'symptoms': [s.strip() for s in self.symptoms.split(',') if s.strip()],
            'medicines': [m.strip() for m in self.medicines.split(',') if m.strip()],
            'precautions': [p.strip() for p in self.precautions.split(',') if p.strip()],
            'severity': self.severity,
            'category': self.category
        }
        if self.description:
            result['description'] = self.description
        if include_related and hasattr(self, 'confidence'):
            result['confidence'] = self.confidence
        return result

    @classmethod
    def search_by_symptoms(cls, symptoms, limit=5):
        if not symptoms:
            return []
        symptoms = [s.lower().strip() for s in symptoms]
        query = db.session.query(
            cls,
            func.count(cls.id).label('match_count')
        )
        conditions = [func.lower(cls.symptoms).like(f'%{symptom}%') for symptom in symptoms]
        query = query.filter(db.or_(*conditions))\
                   .group_by(cls.id)\
                   .order_by(db.desc('match_count'))\
                   .limit(limit)
        results = query.all()
        diseases = []
        for disease, match_count in results:
            disease_dict = disease.to_dict(include_related=False)
            disease_dict['match_count'] = match_count
            disease_dict['match_percentage'] = min(100, int((match_count / len(symptoms)) * 100))
            diseases.append(disease_dict)
        return diseases

    def __repr__(self):
        return f'<Disease {self.name}>'

# Prediction Model
class Prediction(db.Model):
    __tablename__ = 'predictions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    disease_id = db.Column(db.Integer, db.ForeignKey('diseases.id'), nullable=True)
    symptoms_input = db.Column(db.Text, nullable=False)
    predicted_diseases = db.Column(db.Text, nullable=True)
    confidence = db.Column(db.Float, nullable=False)
    duration = db.Column(db.String(50), nullable=True)
    severity = db.Column(db.String(50), nullable=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    user_ip = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)
    feedback = db.Column(db.String(10), nullable=True)
    feedback_comment = db.Column(db.Text, nullable=True)
    disease = db.relationship('Disease', backref='disease_predictions', overlaps="disease_predictions,disease_ref")

    def to_dict(self, include_disease=True):
        result = {
            'id': self.id,
            'disease_id': self.disease_id,
            'symptoms': self.get_symptoms_list(),
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat(),
            'duration': self.duration,
            'severity': self.severity,
            'feedback': self.feedback,
            'feedback_comment': self.feedback_comment
        }
        if self.predicted_diseases:
            try:
                result['predicted_diseases'] = self.get_predicted_diseases()
            except:
                result['predicted_diseases'] = []
        if include_disease and self.disease_ref:
            result['disease'] = self.disease_ref.to_dict()
        return result

    def get_symptoms_list(self):
        if not self.symptoms_input:
            return []
        try:
            import json
            return json.loads(self.symptoms_input)
        except:
            return [s.strip() for s in self.symptoms_input.split(',') if s.strip()]

    def get_predicted_diseases(self):
        if not self.predicted_diseases:
            return []
        try:
            import json
            return json.loads(self.predicted_diseases)
        except:
            return []

    @classmethod
    def get_recent_for_user(cls, user_identifier=None, limit=10):
        query = cls.query.order_by(cls.timestamp.desc())
        if user_identifier:
            if isinstance(user_identifier, int) or user_identifier.isdigit():
                query = query.filter_by(user_id=int(user_identifier))
            else:
                user = User.query.filter_by(username=user_identifier).first()
                if user:
                    query = query.filter_by(user_id=user.id)
        return query.limit(limit).all()

    def __repr__(self):
        return f'<Prediction {self.id} - {self.disease_ref.name if self.disease_ref else "Unknown"}>'

# Statistics Model
class Statistics(db.Model):
    __tablename__ = 'statistics'
    id = db.Column(db.Integer, primary_key=True)
    total_predictions = db.Column(db.Integer, default=0)
    total_feedback = db.Column(db.Integer, default=0)
    positive_feedback = db.Column(db.Integer, default=0)
    most_predicted_disease = db.Column(db.String(200), nullable=True)
    most_common_symptom = db.Column(db.String(200), nullable=True)
    last_updated = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'total_predictions': self.total_predictions,
            'total_feedback': self.total_feedback,
            'positive_feedback_rate': (self.positive_feedback / self.total_feedback * 100) if self.total_feedback > 0 else 0,
            'most_predicted_disease': self.most_predicted_disease,
            'most_common_symptom': self.most_common_symptom,
            'last_updated': self.last_updated.isoformat()
        }

    @classmethod
    def get_or_create(cls):
        stats = cls.query.first()
        if not stats:
            stats = cls()
            db.session.add(stats)
            db.session.commit()
        return stats

    def update_from_prediction(self, prediction):
        self.total_predictions += 1
        self.last_updated = datetime.utcnow()
        if prediction.disease_ref:
            self.most_predicted_disease = prediction.disease_ref.name
        db.session.commit()

    def update_feedback(self, is_positive):
        self.total_feedback += 1
        if is_positive:
            self.positive_feedback += 1
        self.last_updated = datetime.utcnow()
        db.session.commit()

    def __repr__(self):
        return f'<Statistics: {self.total_predictions} predictions>'

# Doctor Model
class Doctor(db.Model):
    __tablename__ = 'doctors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)
    hospital = db.Column(db.String(200), nullable=True)
    city = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    consultations = db.relationship('Consultation', backref='doctor', lazy=True)

    def __repr__(self):
        return f'<Doctor {self.name} - {self.specialty} ({self.city})>'

# Consultation/Report Model
class Consultation(db.Model):
    __tablename__ = 'consultations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id'), nullable=True)
    report_data = db.Column(db.Text, nullable=False) # JSON or formatted string
    status = db.Column(db.String(50), default='sent') # sent, received, archived
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='consultations')
    prediction = db.relationship('Prediction', backref='consultations')

    def __repr__(self):
        return f'<Consultation {self.id} - Status {self.status}>'