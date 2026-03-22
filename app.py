from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_cors import CORS
from flask_login import LoginManager, login_required, current_user, login_user, logout_user
from flask_migrate import Migrate
import joblib
import os
import numpy as np
import json
from datetime import datetime

# Database imports
from db_config import Config, init_db, log_prediction, get_disease_by_name, get_prediction_history
from db_models import Disease, Prediction, User, Doctor
from extensions import db, login_manager

# Import auth blueprint after db to avoid circular imports
from auth import auth_bp, init_auth

# Initialize Flask app with explicit absolute template folder path
app = Flask(
    __name__,
    template_folder=os.path.abspath('templates'),
    static_folder='static'
)

# Enable debug mode for better error messages
app.config['DEBUG'] = True
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config.from_object(Config)
app.secret_key = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
CORS(app)

# Initialize DB
db.init_app(app)

# Configure login manager
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'
login_manager.init_app(app)

# Initialize authentication
init_auth(app)

# Initialize Flask-Migrate
migrate = Migrate(app, db)

# Register blueprints
# Blueprint registered via init_auth(app) above

# Create tables if they don't exist
with app.app_context():
    try:
        db.create_all()
        print("[OK] Database tables created successfully!")
    except Exception as e:
        print(f"[WARN] Database table creation failed: {e}")

# Template context processor for datetime
@app.context_processor
def utility_processor():
    def now():
        return datetime.now()
    return dict(now=now)

# Get the base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, 'models')

# Load the trained model and symptom names
try:
    model = joblib.load(os.path.join(MODELS_DIR, 'best_nb_symptocure_v3.joblib'), mmap_mode='r')
    symptom_names = joblib.load(os.path.join(MODELS_DIR, 'feature_names.joblib'))
    print("[OK] Model loaded successfully!")
except FileNotFoundError as e:
    print(f"[ERROR] Error loading model: {e}")
    print("Please run ml/train_model.py first to train the model.")
    model = None
    symptom_names = None

# Disease-to-medicine mapping
DISEASE_MEDICINES = {
    'Flu': ['Oseltamivir (Tamiflu)', 'Ibuprofen', 'Acetaminophen', 'Rest & Fluids'],
    'Common Cold': ['Vitamin C', 'Zinc lozenges', 'Decongestants', 'Rest & Hydration'],
    'COVID-19': ['Consult healthcare provider', 'Paxlovid (if eligible)', 'Rest & Isolation', 'Monitor oxygen levels'],
    'Gastroenteritis': ['Oral rehydration solution', 'Anti-diarrheal agents', 'Ginger tea', 'Bland diet'],
    'Migraine': ['Sumatriptan', 'Ibuprofen', 'Naproxen', 'Dark room rest'],
    'Pneumonia': ['Antibiotics (if bacterial)', 'Cough medicine', 'Pain relievers', 'Fever reducers'],
    'Bronchitis': ['Cough suppressants', 'Bronchodilators', 'Anti-inflammatory drugs', 'Humidifier'],
    'Sinusitis': ['Saline nasal spray', 'Nasal corticosteroids', 'Decongestants', 'Pain relievers'],
    'Strep Throat': ['Penicillin or Amoxicillin', 'Pain relievers', 'Throat lozenges', 'Salt water gargle'],
    'Breast Cancer': ['Consult Oncologist', 'Surgery (Mastectomy/Lumpectomy)', 'Radiation Therapy', 'Chemotherapy', 'Hormone therapy'],
    'Prostate Cancer': ['Consult Urologist', 'Surgery (Prostatectomy)', 'Radiation Therapy', 'Hormone therapy', 'Active surveillance'],
    'Lung Cancer': ['Consult Oncologist', 'Surgery', 'Radiation Therapy', 'Chemotherapy', 'Targeted drug therapy'],
    'Colorectal Cancer': ['Consult Gastroenterologist', 'Surgery', 'Chemotherapy', 'Radiation', 'Immunotherapy'],
}

# Disease-to-precaution mapping
DISEASE_PRECAUTIONS = {
    'Flu': ['Wash hands frequent', 'Avoid close contact', 'Cover mouth when sneezing', 'Stay home from work'],
    'Common Cold': ['Drink plenty of fluids', 'Get sufficient rest', 'Use a humidifier', 'Eat nutritious food'],
    'COVID-19': ['Wear a mask', 'Self-isolate', 'Monitor oxygen levels', 'Wash hands frequently'],
    'Gastroenteritis': ['Drink electrolyte solutions', 'Eat bland foods (BRAT diet)', 'Avoid dairy and caffeine', 'Wash hands thoroughly'],
    'Migraine': ['Rest in a dark, quiet room', 'Apply cold compress to forehead', 'Manage stress levels', 'Maintain regular sleep schedule'],
    'Pneumonia': ['Get plenty of rest', 'Stay hydrated', 'Avoid smoking/smoke', 'Complete full course of medication'],
    'Bronchitis': ['Avoid lung irritants', 'Use a humidifier', 'Drink warm liquids', 'Rest your voice'],
    'Sinusitis': ['Apply warm compress to face', 'Use saline nasal rinse', 'Stay hydrated', 'Avoid sudden temperature changes'],
    'Strep Throat': ['Gargle with warm salt water', 'Rest your voice', 'Replace your toothbrush', 'Stay hydrated'],
    'Breast Cancer': ['Perform regular self-exams', 'Schedule mammograms as advised', 'Maintain healthy weight', 'Limit alcohol consumption'],
    'Prostate Cancer': ['Regular PSA screenings', 'Healthy diet rich in vegetables', 'Maintain physical activity', 'Consult doctor about risk factors'],
    'Lung Cancer': ['Stop smoking immediately', 'Avoid second-hand smoke', 'Check home for radon', 'Use protective gear in hazardous workplaces'],
    'Colorectal Cancer': ['High-fiber diet', 'Regular screenings (Colonoscopy)', 'Limit red/processed meats', 'Maintain active lifestyle'],
}

# Symptom normalization mapping
SYMPTOM_MAP = {
    # General & Flu-like
    'feverish': 'fever',
    'high fever': 'fever',
    'mild fever': 'fever',
    'fever': 'fever',
    'coughing': 'cough',
    'cough': 'cough',
    'cold': 'feeling cold',
    'feeling cold': 'feeling cold',
    'chills': 'chills',
    'shivering': 'chills',
    'tiredness': 'fatigue',
    'fatigue': 'fatigue',
    'persistent fatigue': 'fatigue',
    'exhaustion': 'fatigue',
    'shortness of breath': 'difficulty breathing',
    'shortness_of_breath': 'difficulty breathing',
    'trouble breathing': 'difficulty breathing',
    'difficulty breathing': 'difficulty breathing',
    'sneezing': 'sneezing',
    'runny nose': 'runny nose',
    'stuffy nose': 'nasal congestion',
    'nasal congestion': 'nasal congestion',
    'sore throat': 'sore throat',
    
    # Weight related
    'unexplained weight loss': 'recent weight loss',
    'sudden weight loss': 'recent weight loss',
    'weight loss': 'recent weight loss',
    'unexplained weight gain': 'weight gain',
    
    # Lumps & Mass
    'new lumps or swelling': 'skin growth',
    'lump': 'skin growth',
    'swelling': 'skin swelling',
    'swollen lymph nodes': 'swollen lymph nodes',
    'lump in neck': 'neck mass',
    'lump in breast': 'lump or mass of breast',
    'breast lump': 'lump or mass of breast',
    'nipple discharge': 'bleeding or discharge from nipple',
    'discharge from nipple': 'bleeding or discharge from nipple',
    'dimpling': 'skin lesion',
    'orange peel skin': 'skin lesion',
    
    # Skin
    'skin changes': 'abnormal appearing skin',
    'skin lesion': 'skin lesion',
    'changing mole': 'change in skin mole size or color',
    'skin rash': 'skin rash',
    'itchy skin': 'itching of skin',
    'redness': 'throat redness',
    'skin redness': 'skin rash',
    
    # Pain
    'muscle ache': 'muscle pain',
    'muscle pain': 'muscle pain',
    'body aches': 'ache all over',
    'body pain': 'ache all over',
    'ache all over': 'ache all over',
    'joint pain': 'joint pain',
    'chest pain': 'sharp chest pain',
    'headache': 'headache',
    
    # Digestive
    'nausea': 'nausea',
    'vomiting': 'vomiting',
    'stomach pain': 'upper abdominal pain',
    'persistent indigestion': 'heartburn',
    'trouble swallowing': 'difficulty in swallowing',
    'voice changes': 'hoarse voice',
    'weak stream': 'symptoms of prostate',
    'blood in semen': 'blood in urine',
    'abdominal discomfort': 'upper abdominal pain',
    'bloating': 'stomach bloating'
}

# Fallback generic precautions
GENERIC_PRECAUTIONS = [
    'Rest and stay hydrated',
    'Monitor your temperature regularly',
    'Follow a light, digestible diet',
    'Avoid self-prescribing strong medications',
    'Stay in a well-ventilated room',
    'Avoid smoking and alcohol'
]


# Home page
@app.route('/')
def home():
    return render_template('home.html')

# Predict page (GET: show form, POST: process)
@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    # Check if user can access predictions
    if current_user.is_doctor() and not current_user.is_approved:
        flash('Your doctor account is pending admin approval.', 'warning')
        return redirect(url_for('auth.pending_approval'))
    
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500
    # Build symptom list from DB if available, otherwise fall back to joblib symptom_names
    try:
        db_symptoms = set()
        diseases = Disease.query.all()
        for d in diseases:
            if d.symptoms:
                parts = [s.strip() for s in d.symptoms.split(',') if s.strip()]
                db_symptoms.update(parts)
        symptoms_list = sorted(db_symptoms) if db_symptoms else (symptom_names or [])
    except Exception:
        symptoms_list = symptom_names or []

    if request.method == 'GET':
        return render_template('predict.html', symptoms=symptoms_list)
    try:
        from validators import Validator, ValidationError, sanitize_input
        
        # Support both form and JSON
        if request.is_json:
            data = request.get_json()
            symptoms_input = data.get('symptoms', [])
            
            # Handle comma-separated string or array
            if isinstance(symptoms_input, str):
                symptoms_input = sanitize_input(symptoms_input)
                selected_symptoms = [s.strip().lower() for s in symptoms_input.split(',') if s.strip()]
            else:
                selected_symptoms = [sanitize_input(str(s)).lower() for s in symptoms_input if s]
        else:
            symptoms_input = request.form.getlist('symptoms')
            selected_symptoms = [sanitize_input(str(s)).lower() for s in symptoms_input if s]
        
        # Validate symptoms using the Validator
        try:
            selected_symptoms = Validator.validate_symptoms(selected_symptoms)
        except ValidationError as e:
            error = str(e)
            if request.is_json:
                return jsonify({'error': error}), 400
            return render_template('predict.html', symptoms=symptom_names, error=error)
            
        if not selected_symptoms or len(selected_symptoms) < 3:
            error = 'Please select at least 3 symptoms for a reliable analysis.'
            if request.is_json:
                return jsonify({'error': error}), 400
            return render_template('predict.html', symptoms=symptom_names, error=error)
            
        # Create feature vector
        feature_vector = np.zeros(len(symptom_names))
        
        # Normalize symptom names for matching (case-insensitive)
        symptom_names_lower = [s.lower() for s in symptom_names]
        
        for symptom in selected_symptoms:
            # Map symptom to its canonical name if a mapping exists
            mapped_symptom = SYMPTOM_MAP.get(symptom.lower(), symptom.lower())
            
            if mapped_symptom in symptom_names_lower:
                idx = symptom_names_lower.index(mapped_symptom)
                feature_vector[idx] = 1
                
        feature_vector = feature_vector.reshape(1, -1)
        predicted_disease_idx = model.predict(feature_vector)[0]
        
        if hasattr(model, 'predict_proba'):
            probabilities = model.predict_proba(feature_vector)[0]
            # Get top 3 indices sorted by probability descending
            # argsort sorts ascending, so we take last 3 and reverse
            top_indices = np.argsort(probabilities)[-3:][::-1]
            top_probs = probabilities[top_indices]
        else:
            # Fallback for models like LinearSVC without calibration
            top_indices = [predicted_disease_idx]
            top_probs = [1.0]
            probabilities = np.zeros(len(symptom_names))
            probabilities[predicted_disease_idx] = 1.0
            
        max_probability = float(top_probs[0])
        confidence_score = round(max_probability * 100, 2)
        
        # Calculate a dynamic "Random Chance" threshold
        # With ~750 diseases, random chance is ~0.13%
        num_classes = len(model.classes_) if hasattr(model, 'classes_') else 759
        random_chance = (1.0 / num_classes) * 100
        
        # Determine Status based on confidence relative to random chance
        # Tightened thresholds to avoid "WTF" results like Bone Cancer for 0.2% matches
        if confidence_score >= 50:
            match_status = 'high'
            status_message = "Strong Match Found"
        elif confidence_score >= 12: # Requires at least 12% confidence for a specific match
            match_status = 'medium'
            status_message = "Specific Match Found"
        elif confidence_score > (random_chance * 5): # Must be at least 5x better than random noise
            match_status = 'broad'
            status_message = "Broad Match (Patterns detected)"
        else:
            # If it's too low (like 0.24%), it IS inconclusive. 
            match_status = 'low'
            status_message = "Inconclusive Result (Symptom overlap is too high)"

        # Get details for top 3 diseases
        top_diseases = []
        try:
            label_encoder = joblib.load(os.path.join(MODELS_DIR, 'label_encoder.joblib'))
        except:
            label_encoder = None

        for i, idx in enumerate(top_indices):
            if label_encoder:
                d_name = str(label_encoder.inverse_transform([idx])[0])
            else:
                d_name = str(idx)
            
            prob = float(top_probs[i])
            
            # Fetch from DB
            d_db = get_disease_by_name(d_name)
            if not d_db:
                 d_db = Disease.query.filter(Disease.name.ilike(f"%{d_name}%")).first()
            
            precautions = []
            medicines = []
            if d_db:
                precautions = [p.strip() for p in d_db.precautions.split(',') if p.strip()]
                medicines = [m.strip() for m in d_db.medicines.split(',') if m.strip()]
            else:
                medicines = DISEASE_MEDICINES.get(d_name, ['Consult a healthcare professional for accurate medication'])
                precautions = DISEASE_PRECAUTIONS.get(d_name, [
                    'Seek immediate medical advice if symptoms worsen',
                    'Avoid strenuous physical activity',
                    'Maintain proper hygiene and sanitation'
                ])
            
            # Final fallback to ensure we always show some basic precautions
            if not precautions or len(precautions) < 2:
                import random
                extra = random.sample(GENERIC_PRECAUTIONS, 2)
                precautions = list(set(precautions + extra))
                precautions.append('Consult a doctor for a personalized treatment plan')
                
            if not medicines:
                medicines = ['Consult a specialist for prescription']

            top_diseases.append({
                'name': d_name,
                'probability': prob,
                'confidence': round(prob * 100, 2),
                'medicines': medicines,
                'precautions': precautions
            })

        # Set main prediction (top 1) variables for backward compatibility
        predicted_disease = top_diseases[0]['name']
        recommended_medicines = top_diseases[0]['medicines']
        
        # Get feature importances for top contributing symptoms (for top 1 disease)
        try:
            if hasattr(model, 'feature_importances_'):
                feature_importances = model.feature_importances_
            elif hasattr(model, 'coef_'):
                feature_importances = np.mean(np.abs(model.coef_), axis=0)
            else:
                feature_importances = np.zeros(len(symptom_names))

            active_features = [(symptom_names[i], feature_importances[i]) 
                             for i in range(len(feature_vector[0])) 
                             if feature_vector[0][i] == 1]
            active_features.sort(key=lambda x: x[1], reverse=True)
            top_features = [{'feature': f[0], 'importance': float(f[1])} 
                          for f in active_features[:5]]
        except:
            top_features = []

        # Log prediction to DB
        # Log prediction to DB
        prediction_id = None
        try:
            disease_db = get_disease_by_name(predicted_disease)
            disease_id = disease_db.id if disease_db else None
            
            # Log the prediction with full results JSON
            new_prediction = log_prediction(
                disease_id=disease_id, 
                symptoms_input=selected_symptoms, 
                confidence=round(float(max_probability) * 100, 2), 
                request=request, 
                user_id=current_user.id,
                predicted_diseases=top_diseases
            )
            if new_prediction:
                prediction_id = new_prediction.id
        except Exception as e:
            print(f"[ERROR] Failed to log prediction: {e}")

        # --- User Trust Model (Urgency Logic) ---
        severity_symptoms = [
            'chest pain', 'shortness of breath', 'chest pressure', 'severe headache',
            'palpitations', 'confusion', 'slurred speech', 'vision loss', 'sudden numbness',
            'suicidal', 'vomiting blood', 'seizures'
        ]
        
        severity_diseases = [
            'heart attack', 'stroke', 'pneumothorax', 'pulmonary embolism', 
            'acute pancreatitis', 'appendicitis', 'sepsis', 'meningitis'
        ]

        urgency_level = 'mild'
        urgency_message = "Your symptoms appear mild. Proceed with awareness and basic care."
        
        # Check 1: Severe Symptoms
        has_severe_symptom = any(s.lower() in severity_symptoms for s in selected_symptoms)
        
        # Check 2: Severe Disease Prediction
        is_severe_disease = any(d.lower() in predicted_disease.lower() for d in severity_diseases)
        
        if has_severe_symptom or is_severe_disease:
            urgency_level = 'severe'
            urgency_message = "🚨 STRONG ADVICE: Your symptoms or prediction indicate a potentially serious condition. Please seek immediate medical attention or visit a hospital."
        elif max_probability < 0.7:  # Low confidence implies ambiguity/persistence
            urgency_level = 'moderate'
            urgency_message = "👨‍⚕️ SUGGESTION: The cause is getting persistent or unclear. We strongly suggest consulting a doctor for a proper diagnosis."
        else:
            urgency_level = 'mild'
            urgency_message = "💡 AWARENESS: Based on your symptoms, here is some guidance. If symptoms persist, consult a professional."

        if request.is_json:
            return jsonify({
                'disease': predicted_disease,
                'probability': float(max_probability),
                'confidence': round(float(max_probability) * 100, 2),
                'medicines': recommended_medicines,
                'selected_symptoms': selected_symptoms,
                'top_features': top_features,
                'top_diseases': top_diseases,
                'urgency': {
                    'level': urgency_level,
                    'message': urgency_message
                },
                'prediction_id': prediction_id,
                'match_status': match_status,
                'status_message': status_message
            })
        return render_template('result.html',
                              disease=predicted_disease,
                              confidence=round(float(max_probability) * 100, 2),
                              medicines=recommended_medicines,
                              selected_symptoms=selected_symptoms,
                              top_diseases=top_diseases,
                              urgency_level=urgency_level,
                              urgency_message=urgency_message,
                              prediction_id=prediction_id,
                              match_status=match_status,
                              status_message=status_message)
    except Exception as e:
        print(f"Error during prediction: {e}")
        import traceback
        traceback.print_exc()
        if request.is_json:
            return jsonify({'error': str(e)}), 400
# Specialization Mapping for Disease Prediction
DISEASE_SPECIALTY_MAP = {
    'Common Cold': 'General Physician',
    'Influenza (Flu)': 'General Physician',
    'Migraine': 'Neurologist',
    'Gastroenteritis (Stomach Flu)': 'Gastroenterologist',
    'Allergic Rhinitis (Hay Fever)': 'General Physician',
    'Dengue Fever': 'Infectious Disease Specialist',
    'COVID-19 (Mild to Moderate)': 'General Physician',
    'Heart Attack': 'Cardiologist',
    'Pneumonia': 'Pulmonologist',
    'Asthma': 'Pulmonologist'
}

# About page
@app.route('/about')
@login_required
def about():
    return render_template('about.html', current_user=current_user)

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's recent predictions
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.timestamp.desc()).limit(10).all()
    return render_template('dashboard.html', current_user=current_user, predictions=predictions)

@app.route('/hospitals')
@login_required
def hospitals():
    return render_template('hospitals.html', current_user=current_user)

@app.route('/doctors')
@login_required
def doctors_list():
    specialty = request.args.get('specialty')
    if specialty:
        doctors = Doctor.query.filter_by(is_available=True, specialty=specialty).all()
    else:
        doctors = Doctor.query.filter_by(is_available=True).all()
    return render_template('doctors.html', doctors=doctors, specialty=specialty)

@app.route('/send_report', methods=['POST'])
@login_required
def send_report():
    try:
        data = request.get_json()
        doctor_id = data.get('doctor_id')
        prediction_id = data.get('prediction_id')
        report_text = data.get('report_text')

        if not all([doctor_id, report_text]):
            return jsonify({'error': 'Missing doctor or report data'}), 400

        consultation = Consultation(
            user_id=current_user.id,
            doctor_id=doctor_id,
            prediction_id=prediction_id,
            report_data=report_text,
            status='sent'
        )
        db.session.add(consultation)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Report sent successfully to the doctor!'})
    except Exception as e:
        print(f"Error sending report: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/generate_report/<int:prediction_id>')
@login_required
def generate_report(prediction_id):
    try:
        prediction = Prediction.query.filter_by(id=prediction_id, user_id=current_user.id).first()
        if not prediction:
            flash("Prediction not found or access denied.", "danger")
            return redirect(url_for('dashboard'))
        
        # Format the report
        user_name = current_user.get_full_name()
        symptoms = prediction.get_symptoms_list()
        
        # Get label encoder to reverse names if needed (though already in predicted_diseases JSON)
        try:
            results = prediction.get_predicted_diseases()
            primary_disease = results[0]['name'] if results else "Unknown"
            confidence = results[0]['confidence'] if results else recommendation.confidence
        except:
            primary_disease = "Analysis results unavailable"
            confidence = prediction.confidence

        # Get additional info from Disease model for report
        disease_info = get_disease_by_name(primary_disease)
        required_specialty = DISEASE_SPECIALTY_MAP.get(primary_disease, 'General Physician')

        report_content = {
            'patient_name': user_name,
            'email': current_user.email,
            'date': prediction.timestamp.strftime("%Y-%m-%d %H:%M"),
            'symptoms': symptoms,
            'primary_prediction': primary_disease,
            'confidence': confidence,
            'required_specialty': required_specialty,
            'precautions': disease_info.precautions.split(',') if disease_info else [],
            'medicines': disease_info.medicines.split(',') if disease_info else [],
            'description': disease_info.description if disease_info else "No additional details available.",
            'additional_info': prediction.predicted_diseases # Full JSON string
        }
        
        return render_template('report.html', report=report_content, prediction_id=prediction_id)
    except Exception as e:
        print(f"Error generating report: {e}")
        flash("Could not generate report.", "danger")
        return redirect(url_for('dashboard'))

@app.route('/profile')
@login_required
def profile():
    # Get user's prediction history
    from db_models import Prediction
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.timestamp.desc()).limit(20).all()
    
    # Calculate stats
    total_predictions = Prediction.query.filter_by(user_id=current_user.id).count()
    
    return render_template('profile.html', 
                         user=current_user, 
                         predictions=predictions,
                         total_predictions=total_predictions)


@app.route('/disease_info', methods=['GET'])
@login_required
def disease_info():
    name = request.args.get('name')
    if not name:
        return jsonify({'error': 'Disease name is required'}), 400
    
    try:
        d_db = get_disease_by_name(name)
        if not d_db:
             d_db = Disease.query.filter(Disease.name.ilike(f"%{name}%")).first()
        
        if d_db:
            return jsonify({
                'name': d_db.name,
                'description': d_db.description,
                'symptoms': [s.strip() for s in d_db.symptoms.split(',') if s.strip()],
                'medicines': [m.strip() for m in d_db.medicines.split(',') if m.strip()],
                'precautions': [p.strip() for p in d_db.precautions.split(',') if p.strip()]
            })
        else:
            return jsonify({'error': f'Disease "{name}" not found'}), 404
    except Exception as e:
        print(f"Error fetching disease info: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/get_symptoms')
def get_symptoms():
    """API endpoint to get available symptoms."""
    # Try to fetch symptoms from DB first
    try:
        db_symptoms = set()
        diseases = Disease.query.all()
        for d in diseases:
            if d.symptoms:
                parts = [s.strip() for s in d.symptoms.split(',') if s.strip()]
                db_symptoms.update(parts)
        symptoms_list = sorted(db_symptoms) if db_symptoms else (symptom_names or [])
    except Exception:
        if symptom_names is None:
            return jsonify({'error': 'Model not loaded'}), 500
        symptoms_list = symptom_names
    return jsonify({'symptoms': symptoms_list})

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("SymptoCure - AI Disease Prediction System")
    print("=" * 50)
    print("Starting Flask application...")
    app.run(debug=True, host='0.0.0.0', port=5001)
