# Phase 2: Doctor Features & Patient Management
## Implementation Roadmap

---

## Overview
This phase focuses on building comprehensive doctor-patient interaction features, including patient management, consultation notes, digital prescriptions, and analytics.

---

## 🎯 Goals
1. Enable doctors to manage their patients effectively
2. Implement consultation and note-taking features
3. Create digital prescription system
4. Build doctor analytics dashboard
5. Implement patient-doctor communication

---

## 📋 Features to Implement

### 1. Patient Management Dashboard

#### Database Models (Add to `db_models.py`)

```python
class PatientDoctor(db.Model):
    """Association table for patient-doctor relationships"""
    __tablename__ = 'patient_doctor'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # active, inactive, completed
    notes = db.Column(db.Text)
    
    # Relationships
    patient = db.relationship('User', foreign_keys=[patient_id], backref='assigned_doctors')
    doctor = db.relationship('User', foreign_keys=[doctor_id], backref='assigned_patients')
    
    def __repr__(self):
        return f'<PatientDoctor {self.patient_id}-{self.doctor_id}>'


class ConsultationNote(db.Model):
    """Consultation notes by doctors"""
    __tablename__ = 'consultation_note'
    
    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(db.Integer, db.ForeignKey('consultation.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    note_type = db.Column(db.String(50))  # diagnosis, treatment, follow-up, general
    title = db.Column(db.String(200))
    content = db.Column(db.Text, nullable=False)
    is_private = db.Column(db.Boolean, default=False)  # Private notes not visible to patient
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    doctor = db.relationship('User', foreign_keys=[doctor_id])
    patient = db.relationship('User', foreign_keys=[patient_id])
    
    def __repr__(self):
        return f'<ConsultationNote {self.id}: {self.title}>'
```

#### Routes (Add to `app.py` or create `doctor_routes.py`)

```python
@app.route('/doctor/patients')
@login_required
@doctor_required
def doctor_patients():
    """View all assigned patients"""
    from db_models import PatientDoctor, Prediction
    
    # Get all patients assigned to this doctor
    patient_relationships = PatientDoctor.query.filter_by(
        doctor_id=current_user.id,
        status='active'
    ).all()
    
    patients_data = []
    for rel in patient_relationships:
        patient = rel.patient
        # Get patient's recent predictions
        recent_predictions = Prediction.query.filter_by(
            user_id=patient.id
        ).order_by(Prediction.timestamp.desc()).limit(5).all()
        
        patients_data.append({
            'patient': patient,
            'relationship': rel,
            'recent_predictions': recent_predictions,
            'total_consultations': Consultation.query.filter_by(
                user_id=patient.id,
                doctor_id=current_user.id
            ).count()
        })
    
    return render_template('doctor/patients.html', patients=patients_data)


@app.route('/doctor/patient/<int:patient_id>')
@login_required
@doctor_required
def patient_detail(patient_id):
    """View detailed patient information"""
    from db_models import PatientDoctor, Prediction, ConsultationNote
    
    # Verify doctor has access to this patient
    relationship = PatientDoctor.query.filter_by(
        doctor_id=current_user.id,
        patient_id=patient_id,
        status='active'
    ).first_or_404()
    
    patient = relationship.patient
    
    # Get patient's medical history
    predictions = Prediction.query.filter_by(
        user_id=patient_id
    ).order_by(Prediction.timestamp.desc()).all()
    
    # Get consultation history
    consultations = Consultation.query.filter_by(
        user_id=patient_id,
        doctor_id=current_user.id
    ).order_by(Consultation.timestamp.desc()).all()
    
    # Get consultation notes
    notes = ConsultationNote.query.filter_by(
        patient_id=patient_id,
        doctor_id=current_user.id
    ).order_by(ConsultationNote.created_at.desc()).all()
    
    return render_template('doctor/patient_detail.html',
                         patient=patient,
                         predictions=predictions,
                         consultations=consultations,
                         notes=notes,
                         relationship=relationship)
```

#### Template (`templates/doctor/patients.html`)

```html
{% extends "base.html" %}

{% block title %}My Patients - SymptoCure{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <h1 class="mb-4"><i class="fas fa-users me-2"></i>My Patients</h1>
        
        <!-- Search and Filter -->
        <div class="card mb-4">
            <div class="card-body">
                <div class="row">
                    <div class="col-md-6">
                        <input type="text" class="form-control" id="searchPatient" 
                               placeholder="Search patients...">
                    </div>
                    <div class="col-md-3">
                        <select class="form-select" id="filterStatus">
                            <option value="">All Status</option>
                            <option value="active">Active</option>
                            <option value="completed">Completed</option>
                        </select>
                    </div>
                    <div class="col-md-3">
                        <button class="btn btn-primary w-100">
                            <i class="fas fa-filter me-2"></i>Filter
                        </button>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Patients List -->
        <div class="row">
            {% for data in patients %}
            <div class="col-md-6 mb-4">
                <div class="card h-100">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start mb-3">
                            <div>
                                <h5 class="card-title mb-1">
                                    {{ data.patient.get_full_name() }}
                                </h5>
                                <p class="text-muted small mb-0">
                                    <i class="fas fa-envelope me-1"></i>{{ data.patient.email }}
                                </p>
                            </div>
                            <span class="badge bg-success">Active</span>
                        </div>
                        
                        <div class="row text-center mb-3">
                            <div class="col-4">
                                <div class="stat-box">
                                    <h4 class="mb-0">{{ data.recent_predictions|length }}</h4>
                                    <small class="text-muted">Predictions</small>
                                </div>
                            </div>
                            <div class="col-4">
                                <div class="stat-box">
                                    <h4 class="mb-0">{{ data.total_consultations }}</h4>
                                    <small class="text-muted">Consultations</small>
                                </div>
                            </div>
                            <div class="col-4">
                                <div class="stat-box">
                                    <h4 class="mb-0">
                                        {{ (data.relationship.assigned_date|string)[:10] }}
                                    </h4>
                                    <small class="text-muted">Since</small>
                                </div>
                            </div>
                        </div>
                        
                        <div class="d-grid gap-2">
                            <a href="{{ url_for('patient_detail', patient_id=data.patient.id) }}" 
                               class="btn btn-primary">
                                <i class="fas fa-eye me-2"></i>View Details
                            </a>
                        </div>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
</div>
{% endblock %}
```

---

### 2. Consultation Notes System

#### Routes

```python
@app.route('/doctor/patient/<int:patient_id>/add-note', methods=['POST'])
@login_required
@doctor_required
def add_consultation_note(patient_id):
    """Add a consultation note"""
    from validators import Validator, ValidationError, sanitize_input
    from db_models import ConsultationNote, PatientDoctor
    
    try:
        # Verify access
        relationship = PatientDoctor.query.filter_by(
            doctor_id=current_user.id,
            patient_id=patient_id,
            status='active'
        ).first_or_404()
        
        # Get and validate form data
        title = sanitize_input(request.form.get('title', ''))
        content = sanitize_input(request.form.get('content', ''))
        note_type = request.form.get('note_type', 'general')
        is_private = request.form.get('is_private') == 'on'
        consultation_id = request.form.get('consultation_id')
        
        # Validate
        title = Validator.validate_text_field(title, "Title", min_length=3, max_length=200)
        content = Validator.validate_text_field(content, "Content", min_length=10, max_length=5000)
        
        # Create note
        note = ConsultationNote(
            doctor_id=current_user.id,
            patient_id=patient_id,
            consultation_id=consultation_id if consultation_id else None,
            title=title,
            content=content,
            note_type=note_type,
            is_private=is_private
        )
        
        db.session.add(note)
        db.session.commit()
        
        flash('Consultation note added successfully!', 'success')
        return redirect(url_for('patient_detail', patient_id=patient_id))
        
    except ValidationError as e:
        flash(str(e), 'danger')
        return redirect(url_for('patient_detail', patient_id=patient_id))
```

---

### 3. Digital Prescription System

#### Database Model

```python
class Prescription(db.Model):
    """Digital prescriptions"""
    __tablename__ = 'prescription'
    
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    consultation_id = db.Column(db.Integer, db.ForeignKey('consultation.id'))
    
    # Prescription details
    diagnosis = db.Column(db.String(500))
    medications = db.Column(db.Text)  # JSON array of medications
    dosage_instructions = db.Column(db.Text)
    duration = db.Column(db.String(100))  # e.g., "7 days", "2 weeks"
    special_instructions = db.Column(db.Text)
    
    # Prescription metadata
    prescription_number = db.Column(db.String(50), unique=True)
    issued_date = db.Column(db.DateTime, default=datetime.utcnow)
    valid_until = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='active')  # active, expired, cancelled
    
    # Digital signature
    doctor_signature = db.Column(db.String(500))  # Base64 encoded signature
    
    # Relationships
    doctor = db.relationship('User', foreign_keys=[doctor_id])
    patient = db.relationship('User', foreign_keys=[patient_id])
    
    def generate_prescription_number(self):
        """Generate unique prescription number"""
        import random
        import string
        prefix = "RX"
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        random_suffix = ''.join(random.choices(string.digits, k=6))
        return f"{prefix}{timestamp}{random_suffix}"
    
    def get_medications_list(self):
        """Parse medications JSON"""
        import json
        try:
            return json.loads(self.medications) if self.medications else []
        except:
            return []
    
    def __repr__(self):
        return f'<Prescription {self.prescription_number}>'
```

#### Routes

```python
@app.route('/doctor/patient/<int:patient_id>/prescribe', methods=['GET', 'POST'])
@login_required
@doctor_required
def create_prescription(patient_id):
    """Create digital prescription"""
    from db_models import Prescription, PatientDoctor
    import json
    from datetime import timedelta
    
    # Verify access
    relationship = PatientDoctor.query.filter_by(
        doctor_id=current_user.id,
        patient_id=patient_id,
        status='active'
    ).first_or_404()
    
    if request.method == 'POST':
        try:
            # Get form data
            diagnosis = sanitize_input(request.form.get('diagnosis', ''))
            duration = request.form.get('duration', '7 days')
            special_instructions = sanitize_input(request.form.get('special_instructions', ''))
            
            # Get medications (dynamic form fields)
            medications = []
            med_count = int(request.form.get('medication_count', 0))
            for i in range(med_count):
                med_name = sanitize_input(request.form.get(f'med_name_{i}', ''))
                med_dosage = sanitize_input(request.form.get(f'med_dosage_{i}', ''))
                med_frequency = sanitize_input(request.form.get(f'med_frequency_{i}', ''))
                
                if med_name and med_dosage:
                    medications.append({
                        'name': med_name,
                        'dosage': med_dosage,
                        'frequency': med_frequency
                    })
            
            # Create prescription
            prescription = Prescription(
                doctor_id=current_user.id,
                patient_id=patient_id,
                diagnosis=diagnosis,
                medications=json.dumps(medications),
                duration=duration,
                special_instructions=special_instructions,
                valid_until=datetime.utcnow() + timedelta(days=30)
            )
            
            prescription.prescription_number = prescription.generate_prescription_number()
            
            db.session.add(prescription)
            db.session.commit()
            
            flash('Prescription created successfully!', 'success')
            return redirect(url_for('view_prescription', prescription_id=prescription.id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating prescription: {str(e)}', 'danger')
    
    return render_template('doctor/create_prescription.html', patient=relationship.patient)
```

---

### 4. Doctor Analytics Dashboard

#### Routes

```python
@app.route('/doctor/analytics')
@login_required
@doctor_required
def doctor_analytics():
    """Doctor analytics dashboard"""
    from db_models import PatientDoctor, Consultation, Prescription
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    # Get date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=30)
    
    # Total patients
    total_patients = PatientDoctor.query.filter_by(
        doctor_id=current_user.id,
        status='active'
    ).count()
    
    # Total consultations
    total_consultations = Consultation.query.filter_by(
        doctor_id=current_user.id
    ).count()
    
    # Consultations this month
    consultations_this_month = Consultation.query.filter(
        Consultation.doctor_id == current_user.id,
        Consultation.timestamp >= start_date
    ).count()
    
    # Total prescriptions
    total_prescriptions = Prescription.query.filter_by(
        doctor_id=current_user.id
    ).count()
    
    # Most common diagnoses
    common_diagnoses = db.session.query(
        Prescription.diagnosis,
        func.count(Prescription.id).label('count')
    ).filter(
        Prescription.doctor_id == current_user.id
    ).group_by(
        Prescription.diagnosis
    ).order_by(
        func.count(Prescription.id).desc()
    ).limit(10).all()
    
    # Consultation trend (last 7 days)
    consultation_trend = []
    for i in range(7):
        date = end_date - timedelta(days=i)
        count = Consultation.query.filter(
            Consultation.doctor_id == current_user.id,
            func.date(Consultation.timestamp) == date.date()
        ).count()
        consultation_trend.append({
            'date': date.strftime('%Y-%m-%d'),
            'count': count
        })
    
    return render_template('doctor/analytics.html',
                         total_patients=total_patients,
                         total_consultations=total_consultations,
                         consultations_this_month=consultations_this_month,
                         total_prescriptions=total_prescriptions,
                         common_diagnoses=common_diagnoses,
                         consultation_trend=consultation_trend)
```

---

## 🗂️ File Structure

```
sympto_cure/
├── templates/
│   └── doctor/
│       ├── patients.html
│       ├── patient_detail.html
│       ├── create_prescription.html
│       ├── view_prescription.html
│       └── analytics.html
├── static/
│   ├── css/
│   │   └── doctor.css
│   └── js/
│       └── doctor.js
├── db_models.py (update)
├── app.py (update)
└── doctor_routes.py (new)
```

---

## ✅ Testing Checklist

- [ ] Doctor can view all assigned patients
- [ ] Doctor can view patient details
- [ ] Doctor can add consultation notes
- [ ] Doctor can create prescriptions
- [ ] Doctor can view analytics
- [ ] Patients can view their prescriptions
- [ ] Validation works on all forms
- [ ] Access control prevents unauthorized access

---

## 📚 Next Steps

After implementing Phase 2:
1. Test all doctor features thoroughly
2. Gather feedback from test users
3. Optimize database queries
4. Add export functionality (PDF prescriptions)
5. Implement email notifications
6. Move to Phase 3 (Advanced Analytics)

---

**Estimated Time**: 2-3 days  
**Difficulty**: Medium  
**Dependencies**: Phase 1 (Security Validation) completed
