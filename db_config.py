"""
Database configuration and utilities for SymptoCure
"""
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database Configuration
# Update these with your MySQL credentials
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')
DB_NAME = os.getenv('DB_NAME', 'symptocure')
DB_PORT = os.getenv('DB_PORT', '3306')

# SQLAlchemy connection string - Using SQLite for development
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'symptocure.db')

# Flask config
class Config:
    """Flask app configuration"""
    SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {}
    
    # For development only - remove in production
    SECRET_KEY = 'dev-key-123'  # Change this in production


def init_db(app):
    """Initialize database with Flask app"""
    from extensions import db
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        print("[OK] Database initialized successfully!")


def get_disease_by_name(disease_name):
    """Get disease details from database"""
    from db_models import Disease
    from extensions import db
    try:
        # First try exact match
        disease = Disease.query.filter_by(name=disease_name).first()
        if not disease:
            # Try case-insensitive search
            disease = Disease.query.filter(
                db.func.lower(Disease.name) == disease_name.lower()
            ).first()
        return disease
    except Exception as e:
        print(f"[ERROR] Error fetching disease '{disease_name}': {str(e)}")
        return None


def get_prediction_history(limit=100):
    """Get recent prediction history"""
    from db_models import Prediction, Disease
    try:
        return Prediction.query.outerjoin(
            Disease, Prediction.disease_id == Disease.id
        ).order_by(
            Prediction.timestamp.desc()
        ).limit(limit).all()
    except Exception as e:
        print(f"[ERROR] Error fetching prediction history: {str(e)}")
        return []


def log_prediction(disease_id, symptoms_input, confidence, request=None, user_id=None, predicted_diseases=None):
    """Log a prediction to database"""
    from db_models import Prediction, Statistics
    from extensions import db
    
    if not isinstance(symptoms_input, str):
        symptoms_input = json.dumps(symptoms_input) if isinstance(symptoms_input, (list, tuple)) else str(symptoms_input)
        
    try:
        # Get user IP and user agent
        user_ip = None
        user_agent = None
        if request:
            user_ip = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')[:500]

        prediction = Prediction(
            disease_id=disease_id,
            symptoms_input=symptoms_input,
            predicted_diseases=json.dumps(predicted_diseases) if predicted_diseases else None,
            confidence=confidence,
            user_ip=user_ip,
            user_agent=user_agent,
            user_id=user_id
        )
        
        db.session.add(prediction)
        
        # Update statistics
        stats = Statistics.query.first()
        if stats:
            stats.total_predictions += 1
        else:
            stats = Statistics(total_predictions=1)
            db.session.add(stats)
            
        db.session.commit()
        return prediction
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Failed to log prediction: {str(e)}")
        return None


def get_dashboard_stats():
    """Get statistics for dashboard"""
    from db_models import Statistics, Prediction, Disease
    
    try:
        stats = Statistics.query.first()
        if not stats:
            return {
                'total_predictions': 0,
                'most_common_disease': 'N/A',
                'disease_count': 0,
                'recent_predictions': []
            }
            
        # Get recent predictions with disease names
        recent_predictions = db.session.query(
            Prediction,
            Disease.name
        ).outerjoin(
            Disease, Prediction.disease_id == Disease.id
        ).order_by(
            Prediction.timestamp.desc()
        ).limit(10).all()
        
        # Format recent predictions
        formatted_predictions = [{
            'id': pred.id,
            'disease': name or 'Unknown',
            'symptoms': pred.symptoms_input.split(','),
            'confidence': pred.confidence,
            'timestamp': pred.timestamp.isoformat(),
            'user_agent': pred.user_agent
        } for pred, name in recent_predictions]
        
        # Get disease count
        disease_count = Disease.query.count()
        
        return {
            'total_predictions': stats.total_predictions,
            'most_common_disease': stats.most_predicted_disease or 'N/A',
            'disease_count': disease_count,
            'recent_predictions': formatted_predictions
        }
        
    except Exception as e:
        print(f"[ERROR] Error getting dashboard stats: {str(e)}")
        return {
            'total_predictions': 0,
            'most_common_disease': 'Error',
            'disease_count': 0,
            'recent_predictions': []
        }


def get_statistics():
    """Get global statistics"""
    from db_models import Statistics, Prediction
    
    stats = Statistics.query.first()
    if not stats:
        stats = Statistics()
    
    # Get most predicted disease
    from sqlalchemy import func
    most_predicted = db.session.query(
        func.count(Prediction.disease_id),
        Prediction.disease_id
    ).group_by(Prediction.disease_id).order_by(func.count(Prediction.disease_id).desc()).first()
    
    if most_predicted and most_predicted[1]:
        from db_models import Disease
        disease = Disease.query.get(most_predicted[1])
        if disease:
            stats.most_predicted_disease = disease.name
    
    return {
        'total_predictions': stats.total_predictions if stats else 0,
        'most_predicted_disease': stats.most_predicted_disease if stats else None
    }
