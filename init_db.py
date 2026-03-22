"""
Initialize the database with sample data
"""
import os
import sys
from datetime import datetime, timedelta
import random
from flask import Flask

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db_models import Disease, Prediction, Statistics
from extensions import db
from db_config import Config

def create_sample_diseases():
    """Create sample disease data"""
    diseases = [
        {
            'name': 'Common Cold',
            'description': 'A viral infection of the upper respiratory tract that primarily affects the nose and throat.',
            'symptoms': 'runny nose, sneezing, sore throat, cough, mild fever, congestion',
            'medicines': 'Paracetamol 500mg, Cetirizine 10mg, Lozenges',
            'precautions': 'Get plenty of rest, Drink warm fluids, Use a humidifier, Wash hands frequently, Avoid close contact with others',
            'severity': 'mild',
            'category': 'respiratory'
        },
        {
            'name': 'Influenza (Flu)',
            'description': 'A contagious respiratory illness caused by influenza viruses that infect the nose, throat, and sometimes the lungs.',
            'symptoms': 'high fever, chills, cough, body aches, headache, fatigue, sore throat, runny nose',
            'medicines': 'Oseltamivir (Tamiflu), Zanamivir (Relenza), Paracetamol 650mg, Ibuprofen 400mg',
            'precautions': 'Get annual flu vaccination, Stay home when sick, Cover coughs and sneezes, Wash hands frequently, Disinfect surfaces regularly',
            'severity': 'moderate',
            'category': 'respiratory'
        },
        {
            'name': 'Migraine',
            'description': 'A neurological condition that can cause severe throbbing pain or a pulsing sensation, usually on one side of the head.',
            'symptoms': 'severe headache, sensitivity to light, sensitivity to sound, nausea, vomiting, dizziness, blurred vision',
            'medicines': 'Sumatriptan, Rizatriptan, Ibuprofen 400-600mg, Paracetamol 1000mg, Anti-nausea medications',
            'precautions': 'Identify and avoid triggers, Maintain regular sleep schedule, Stay hydrated, Practice stress management techniques, Consider preventive medications if frequent',
            'severity': 'moderate',
            'category': 'neurological'
        },
        {
            'name': 'Gastroenteritis (Stomach Flu)',
            'description': 'An inflammation of the stomach and intestines, typically resulting from bacterial toxins or viral infection.',
            'symptoms': 'diarrhea, vomiting, stomach pain, abdominal cramps, nausea, low-grade fever',
            'medicines': 'Oral rehydration solution (ORS), Loperamide (Imodium), Ondansetron, Paracetamol 500mg',
            'precautions': 'Drink plenty of clear fluids, Avoid dairy and caffeine, Practice good hand hygiene, Disinfect contaminated surfaces, Gradually reintroduce bland foods',
            'severity': 'moderate',
            'category': 'digestive'
        },
        {
            'name': 'Allergic Rhinitis (Hay Fever)',
            'description': 'An allergic response causing itchy, watery eyes, sneezing, and other symptoms when exposed to allergens.',
            'symptoms': 'sneezing, runny nose, itchy eyes, nasal congestion, postnasal drip, watery eyes',
            'medicines': 'Cetirizine 10mg, Loratadine 10mg, Fluticasone nasal spray, Antihistamine eye drops',
            'precautions': 'Identify and avoid allergens, Keep windows closed during high pollen count, Use air purifiers, Wash bedding in hot water weekly, Shower after being outdoors',
            'severity': 'mild',
            'category': 'allergy'
        }
    ]
    
    for disease_data in diseases:
        # Check if disease already exists
        if not Disease.query.filter_by(name=disease_data['name']).first():
            disease = Disease(**disease_data)
            db.session.add(disease)
    
    db.session.commit()
    print(f"Added {len(diseases)} sample diseases to the database.")

def create_sample_predictions():
    """Create sample prediction history"""
    diseases = Disease.query.all()
    if not diseases:
        print("No diseases found. Please add diseases first.")
        return
    
    # Create some sample predictions
    symptoms_list = [
        "fever, cough, headache",
        "sore throat, runny nose, sneezing",
        "nausea, vomiting, diarrhea",
        "severe headache, sensitivity to light",
        "itchy eyes, runny nose, sneezing"
    ]
    
    for i in range(10):
        disease = random.choice(diseases)
        prediction = Prediction(
            disease_id=disease.id,
            symptoms_input=random.choice(symptoms_list),
            predicted_diseases=f"[{{'name': '{disease.name}', 'confidence': {random.uniform(70, 95):.2f}}}]",
            confidence=random.uniform(70, 95),
            duration=f"{random.randint(1, 7)}-{random.randint(8, 14)} days",
            severity=random.choice(['mild', 'moderate', 'severe']),
            timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
            user_ip=f"192.168.1.{random.randint(1, 255)}",
            user_agent=f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/9{random.randint(0,9)}.0.1234.56 Safari/537.36",
            feedback=random.choice([None, 'positive', 'negative']),
            feedback_comment=random.choice([None, 'Very accurate!', 'Not what I expected', 'Helpful diagnosis'])
        )
        db.session.add(prediction)
    
    db.session.commit()
    print("Added sample prediction history.")

def init_statistics():
    """Initialize statistics"""
    if not Statistics.query.first():
        stats = Statistics(
            total_predictions=10,
            total_feedback=5,
            positive_feedback=4,
            most_predicted_disease='Common Cold',
            most_common_symptom='fever',
            last_updated=datetime.utcnow()
        )
        db.session.add(stats)
        db.session.commit()
        print("Initialized statistics.")

if __name__ == '__main__':
    # Create and configure the Flask app
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        print("Initializing database...")
        db.create_all()
        print("Creating sample data...")
        create_sample_diseases()
        create_sample_predictions()
        init_statistics()
        print("Database initialization complete!")
