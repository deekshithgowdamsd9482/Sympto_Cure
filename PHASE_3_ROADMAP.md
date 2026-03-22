# Phase 3: Advanced Analytics & UX Improvements
## Implementation Roadmap

---

## Overview
This phase focuses on implementing advanced analytics, improving user experience with enhanced features, and adding intelligent symptom categorization and search capabilities.

---

## 🎯 Goals
1. Build comprehensive admin analytics dashboard
2. Implement symptom categorization by body system
3. Add fuzzy search for symptom matching
4. Create recent searches feature
5. Enhance UX with progressive features
6. Implement data visualization

---

## 📋 Features to Implement

### 1. Admin Analytics Dashboard

#### Database Models (Add to `db_models.py`)

```python
class SystemMetric(db.Model):
    """Track system metrics over time"""
    __tablename__ = 'system_metric'
    
    id = db.Column(db.Integer, primary_key=True)
    metric_type = db.Column(db.String(50))  # users, predictions, accuracy, response_time
    metric_value = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    metadata = db.Column(db.Text)  # JSON for additional data
    
    def __repr__(self):
        return f'<SystemMetric {self.metric_type}: {self.metric_value}>'


class AuditLog(db.Model):
    """Audit log for admin actions"""
    __tablename__ = 'audit_log'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100))  # login, create_user, delete_user, etc.
    resource_type = db.Column(db.String(50))  # user, prediction, doctor, etc.
    resource_id = db.Column(db.Integer)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    details = db.Column(db.Text)  # JSON with additional details
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.action} by {self.user_id}>'
```

#### Analytics Routes

```python
@app.route('/admin/analytics')
@login_required
@admin_required
def admin_analytics():
    """Comprehensive admin analytics dashboard"""
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    # Date ranges
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # User Statistics
    total_users = User.query.count()
    users_this_month = User.query.filter(
        User.created_at >= month_ago
    ).count()
    
    active_users = User.query.filter(
        User.last_login >= week_ago
    ).count()
    
    # Role breakdown
    role_stats = db.session.query(
        User.role,
        func.count(User.id).label('count')
    ).group_by(User.role).all()
    
    # Prediction Statistics
    total_predictions = Prediction.query.count()
    predictions_this_month = Prediction.query.filter(
        Prediction.timestamp >= month_ago
    ).count()
    
    # Average confidence score
    avg_confidence = db.session.query(
        func.avg(Prediction.confidence)
    ).scalar() or 0
    
    # Most common diseases
    popular_diseases = db.session.query(
        Disease.name,
        func.count(Prediction.id).label('count')
    ).join(
        Prediction, Prediction.disease_id == Disease.id
    ).group_by(
        Disease.name
    ).order_by(
        func.count(Prediction.id).desc()
    ).limit(10).all()
    
    # Most searched symptoms
    symptom_frequency = {}
    predictions = Prediction.query.all()
    for pred in predictions:
        symptoms = pred.get_symptoms_list()
        for symptom in symptoms:
            symptom_frequency[symptom] = symptom_frequency.get(symptom, 0) + 1
    
    top_symptoms = sorted(
        symptom_frequency.items(),
        key=lambda x: x[1],
        reverse=True
    )[:20]
    
    # Doctor Statistics
    total_doctors = User.query.filter_by(role='doctor').count()
    approved_doctors = User.query.filter_by(
        role='doctor',
        is_approved=True
    ).count()
    pending_doctors = total_doctors - approved_doctors
    
    # Consultation Statistics
    total_consultations = Consultation.query.count()
    consultations_this_month = Consultation.query.filter(
        Consultation.timestamp >= month_ago
    ).count()
    
    # Prediction accuracy trend (last 30 days)
    accuracy_trend = []
    for i in range(30):
        date = today - timedelta(days=i)
        daily_predictions = Prediction.query.filter(
            func.date(Prediction.timestamp) == date
        ).all()
        
        if daily_predictions:
            avg_conf = sum(p.confidence for p in daily_predictions) / len(daily_predictions)
            accuracy_trend.append({
                'date': date.strftime('%Y-%m-%d'),
                'confidence': round(avg_conf, 2),
                'count': len(daily_predictions)
            })
    
    # User growth trend (last 12 months)
    user_growth = []
    for i in range(12):
        month_start = today.replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)
        
        count = User.query.filter(
            User.created_at >= month_start,
            User.created_at < month_end
        ).count()
        
        user_growth.append({
            'month': month_start.strftime('%b %Y'),
            'count': count
        })
    
    return render_template('admin/analytics.html',
                         total_users=total_users,
                         users_this_month=users_this_month,
                         active_users=active_users,
                         role_stats=role_stats,
                         total_predictions=total_predictions,
                         predictions_this_month=predictions_this_month,
                         avg_confidence=round(avg_confidence, 2),
                         popular_diseases=popular_diseases,
                         top_symptoms=top_symptoms,
                         total_doctors=total_doctors,
                         approved_doctors=approved_doctors,
                         pending_doctors=pending_doctors,
                         total_consultations=total_consultations,
                         consultations_this_month=consultations_this_month,
                         accuracy_trend=accuracy_trend,
                         user_growth=user_growth)
```

---

### 2. Symptom Categorization System

#### Database Model

```python
class SymptomCategory(db.Model):
    """Categorize symptoms by body system"""
    __tablename__ = 'symptom_category'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True)  # Respiratory, Cardiovascular, etc.
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))  # Font Awesome icon class
    color = db.Column(db.String(20))  # Hex color code
    display_order = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f'<SymptomCategory {self.name}>'


class CategorizedSymptom(db.Model):
    """Map symptoms to categories"""
    __tablename__ = 'categorized_symptom'
    
    id = db.Column(db.Integer, primary_key=True)
    symptom_name = db.Column(db.String(200), unique=True)
    category_id = db.Column(db.Integer, db.ForeignKey('symptom_category.id'))
    severity_level = db.Column(db.Integer, default=1)  # 1-5 scale
    common_in_age_group = db.Column(db.String(50))  # children, adults, elderly, all
    
    category = db.relationship('SymptomCategory', backref='symptoms')
    
    def __repr__(self):
        return f'<CategorizedSymptom {self.symptom_name}>'
```

#### Seed Data Script

```python
def seed_symptom_categories():
    """Populate symptom categories"""
    categories = [
        {
            'name': 'Respiratory',
            'description': 'Symptoms related to breathing and lungs',
            'icon': 'fa-lungs',
            'color': '#4361ee',
            'symptoms': ['cough', 'shortness of breath', 'wheezing', 'chest tightness', 
                        'runny nose', 'nasal congestion', 'sore throat', 'sneezing']
        },
        {
            'name': 'Cardiovascular',
            'description': 'Heart and blood vessel related symptoms',
            'icon': 'fa-heart-pulse',
            'color': '#ef476f',
            'symptoms': ['chest pain', 'palpitations', 'irregular heartbeat', 
                        'swelling in legs', 'dizziness', 'fainting']
        },
        {
            'name': 'Neurological',
            'description': 'Brain and nervous system symptoms',
            'icon': 'fa-brain',
            'color': '#7209b7',
            'symptoms': ['headache', 'migraine', 'dizziness', 'confusion', 
                        'numbness', 'tingling', 'seizures', 'memory loss']
        },
        {
            'name': 'Gastrointestinal',
            'description': 'Digestive system symptoms',
            'icon': 'fa-stomach',
            'color': '#06d6a0',
            'symptoms': ['nausea', 'vomiting', 'diarrhea', 'constipation', 
                        'abdominal pain', 'bloating', 'heartburn', 'loss of appetite']
        },
        {
            'name': 'Musculoskeletal',
            'description': 'Muscles, bones, and joints',
            'icon': 'fa-bone',
            'color': '#ffd166',
            'symptoms': ['joint pain', 'muscle pain', 'back pain', 'stiffness', 
                        'swelling', 'weakness', 'limited mobility']
        },
        {
            'name': 'Dermatological',
            'description': 'Skin related symptoms',
            'icon': 'fa-hand-dots',
            'color': '#f72585',
            'symptoms': ['rash', 'itching', 'redness', 'swelling', 'skin lesion', 
                        'hives', 'dry skin', 'skin changes']
        },
        {
            'name': 'General',
            'description': 'General body symptoms',
            'icon': 'fa-user',
            'color': '#8d99ae',
            'symptoms': ['fever', 'fatigue', 'weakness', 'weight loss', 
                        'weight gain', 'chills', 'night sweats', 'malaise']
        }
    ]
    
    for cat_data in categories:
        category = SymptomCategory(
            name=cat_data['name'],
            description=cat_data['description'],
            icon=cat_data['icon'],
            'color': cat_data['color']
        )
        db.session.add(category)
        db.session.flush()
        
        for symptom in cat_data['symptoms']:
            cat_symptom = CategorizedSymptom(
                symptom_name=symptom,
                category_id=category.id
            )
            db.session.add(cat_symptom)
    
    db.session.commit()
    print("Symptom categories seeded successfully!")
```

#### API Route for Categorized Symptoms

```python
@app.route('/api/symptoms/categorized')
def get_categorized_symptoms():
    """Get symptoms organized by category"""
    categories = SymptomCategory.query.order_by(
        SymptomCategory.display_order
    ).all()
    
    result = []
    for category in categories:
        result.append({
            'id': category.id,
            'name': category.name,
            'description': category.description,
            'icon': category.icon,
            'color': category.color,
            'symptoms': [
                {
                    'name': s.symptom_name,
                    'severity': s.severity_level
                }
                for s in category.symptoms
            ]
        })
    
    return jsonify(result)
```

---

### 3. Fuzzy Search Implementation

#### Install FuzzyWuzzy

```bash
pip install fuzzywuzzy python-Levenshtein
```

#### Fuzzy Search Route

```python
from fuzzywuzzy import fuzz, process

@app.route('/api/symptoms/search')
def fuzzy_symptom_search():
    """Fuzzy search for symptoms"""
    query = request.args.get('q', '').strip().lower()
    limit = int(request.args.get('limit', 10))
    
    if not query or len(query) < 2:
        return jsonify([])
    
    # Get all symptoms
    all_symptoms = [s.symptom_name for s in CategorizedSymptom.query.all()]
    
    # Perform fuzzy matching
    matches = process.extract(query, all_symptoms, limit=limit, scorer=fuzz.partial_ratio)
    
    # Filter by minimum score (70%)
    results = []
    for symptom, score in matches:
        if score >= 70:
            cat_symptom = CategorizedSymptom.query.filter_by(
                symptom_name=symptom
            ).first()
            
            results.append({
                'symptom': symptom,
                'score': score,
                'category': cat_symptom.category.name if cat_symptom else 'General',
                'category_color': cat_symptom.category.color if cat_symptom else '#8d99ae'
            })
    
    return jsonify(results)
```

---

### 4. Recent Searches Feature

#### Database Model

```python
class RecentSearch(db.Model):
    """Track user's recent symptom searches"""
    __tablename__ = 'recent_search'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    symptoms = db.Column(db.Text)  # JSON array of symptoms
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    prediction_id = db.Column(db.Integer, db.ForeignKey('prediction.id'))
    
    user = db.relationship('User', backref='recent_searches')
    
    def get_symptoms_list(self):
        import json
        try:
            return json.loads(self.symptoms) if self.symptoms else []
        except:
            return []
    
    def __repr__(self):
        return f'<RecentSearch {self.user_id} at {self.timestamp}>'
```

#### Routes

```python
@app.route('/api/recent-searches')
@login_required
def get_recent_searches():
    """Get user's recent searches"""
    searches = RecentSearch.query.filter_by(
        user_id=current_user.id
    ).order_by(
        RecentSearch.timestamp.desc()
    ).limit(10).all()
    
    return jsonify([
        {
            'id': s.id,
            'symptoms': s.get_symptoms_list(),
            'timestamp': s.timestamp.isoformat(),
            'prediction_id': s.prediction_id
        }
        for s in searches
    ])


def save_recent_search(user_id, symptoms, prediction_id=None):
    """Save a recent search"""
    import json
    
    search = RecentSearch(
        user_id=user_id,
        symptoms=json.dumps(symptoms),
        prediction_id=prediction_id
    )
    
    db.session.add(search)
    
    # Keep only last 20 searches per user
    old_searches = RecentSearch.query.filter_by(
        user_id=user_id
    ).order_by(
        RecentSearch.timestamp.desc()
    ).offset(20).all()
    
    for old in old_searches:
        db.session.delete(old)
    
    db.session.commit()
```

---

### 5. Enhanced Predict Page with Categories

#### Updated Template (`templates/predict.html`)

```html
<!-- Add category tabs -->
<div class="mb-4">
    <h3 class="h6 fw-700 mb-3">
        <i class="fas fa-layer-group text-primary me-2"></i>Browse by Category
    </h3>
    
    <ul class="nav nav-pills mb-3" id="categoryTabs" role="tablist">
        <li class="nav-item" role="presentation">
            <button class="nav-link active" data-bs-toggle="pill" 
                    data-bs-target="#all-symptoms" type="button">
                All Symptoms
            </button>
        </li>
        {% for category in categories %}
        <li class="nav-item" role="presentation">
            <button class="nav-link" data-bs-toggle="pill" 
                    data-bs-target="#cat-{{ category.id }}" type="button">
                <i class="{{ category.icon }} me-1"></i>{{ category.name }}
            </button>
        </li>
        {% endfor %}
    </ul>
    
    <div class="tab-content" id="categoryTabContent">
        <div class="tab-pane fade show active" id="all-symptoms">
            <div class="pills-container" id="symptomPills">
                <!-- All symptoms pills -->
            </div>
        </div>
        
        {% for category in categories %}
        <div class="tab-pane fade" id="cat-{{ category.id }}">
            <div class="pills-container">
                {% for symptom in category.symptoms %}
                <div class="pill" data-symptom="{{ symptom.symptom_name }}" 
                     style="border-color: {{ category.color }}">
                    {{ symptom.symptom_name }}
                </div>
                {% endfor %}
            </div>
        </div>
        {% endfor %}
    </div>
</div>

<!-- Recent Searches -->
<div class="card mb-4" id="recentSearches" style="display: none;">
    <div class="card-body">
        <h6 class="fw-700 mb-3">
            <i class="fas fa-history text-primary me-2"></i>Recent Searches
        </h6>
        <div id="recentSearchesList"></div>
    </div>
</div>
```

#### JavaScript for Recent Searches

```javascript
// Load recent searches
async function loadRecentSearches() {
    try {
        const response = await fetch('/api/recent-searches');
        const searches = await response.json();
        
        if (searches.length > 0) {
            const container = document.getElementById('recentSearchesList');
            const recentCard = document.getElementById('recentSearches');
            
            container.innerHTML = searches.map(search => `
                <div class="recent-search-item mb-2 p-2 border rounded" 
                     onclick="loadSearch(${search.id})" style="cursor: pointer;">
                    <small class="text-muted">${new Date(search.timestamp).toLocaleDateString()}</small>
                    <div class="d-flex flex-wrap gap-1 mt-1">
                        ${search.symptoms.map(s => `
                            <span class="badge bg-light text-dark">${s}</span>
                        `).join('')}
                    </div>
                </div>
            `).join('');
            
            recentCard.style.display = 'block';
        }
    } catch (error) {
        console.error('Error loading recent searches:', error);
    }
}

function loadSearch(searchId) {
    // Load symptoms from a recent search
    fetch(`/api/recent-searches/${searchId}`)
        .then(r => r.json())
        .then(search => {
            search.symptoms.forEach(symptom => {
                addSymptomToSet(symptom);
            });
            updateSelectedTags();
        });
}

// Call on page load
document.addEventListener('DOMContentLoaded', loadRecentSearches);
```

---

## 📊 Data Visualization

### Install Chart.js

```html
<!-- Add to base.html -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
```

### Analytics Charts

```javascript
// User Growth Chart
const userGrowthCtx = document.getElementById('userGrowthChart');
new Chart(userGrowthCtx, {
    type: 'line',
    data: {
        labels: {{ user_growth_labels|tojson }},
        datasets: [{
            label: 'New Users',
            data: {{ user_growth_data|tojson }},
            borderColor: 'rgb(67, 97, 238)',
            backgroundColor: 'rgba(67, 97, 238, 0.1)',
            tension: 0.4
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: {
                display: true
            }
        }
    }
});

// Disease Distribution Chart
const diseaseCtx = document.getElementById('diseaseChart');
new Chart(diseaseCtx, {
    type: 'doughnut',
    data: {
        labels: {{ disease_labels|tojson }},
        datasets: [{
            data: {{ disease_data|tojson }},
            backgroundColor: [
                '#4361ee', '#ef476f', '#06d6a0', '#ffd166', '#7209b7'
            ]
        }]
    }
});
```

---

## ✅ Testing Checklist

- [ ] Admin can view comprehensive analytics
- [ ] Symptom categories display correctly
- [ ] Fuzzy search finds similar symptoms
- [ ] Recent searches save and load properly
- [ ] Charts render correctly
- [ ] All data is accurate
- [ ] Performance is acceptable

---

## 📚 Dependencies

```txt
# Add to requirements.txt
fuzzywuzzy>=0.18.0
python-Levenshtein>=0.21.0
```

---

**Estimated Time**: 3-4 days  
**Difficulty**: Medium-High  
**Dependencies**: Phase 1 & 2 completed
