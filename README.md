# 🏥 SymptoCure - AI Disease Prediction System

SymptoCure is an intelligent web application that predicts diseases based on user-reported symptoms using machine learning. Built with Flask and scikit-learn, it provides an intuitive interface for symptom checking and disease prediction.

## Features

✨ **Key Features:**
- 🤖 AI-powered disease prediction using Random Forest classifier
- 🏥 Hospital-style user interface with responsive design
- 📊 Confidence scores for predictions
- 💊 Recommended medicines/actions for predicted diseases
- ⚕️ Professional medical disclaimer
- 🔄 CORS-enabled API for integration
- 📱 Mobile-friendly design

## Project Structure

```
sympto_cure/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── ml/
│   └── train_model.py             # ML model training script
├── models/
│   ├── rf_model.joblib            # Trained Random Forest model
│   └── symptom_names.joblib       # Symptom names mapping
├── templates/
│   └── index.html                 # Main UI template
└── static/
    └── style.css                  # Hospital-style CSS
```

## Symptoms Supported

The system recognizes the following symptoms:
- Fever
- Cough
- Headache
- Sore throat
- Fatigue
- Chest pain
- Nausea
- Vomiting
- Shortness of breath
- Body ache

## Diseases Predicted

The trained model can predict:
- **Flu** (Influenza)
- **Common Cold**
- **COVID-19**
- **Gastroenteritis**

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone/Navigate to the project directory:**
   ```bash
   cd sympto_cure
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Train the ML model:**
   ```bash
   python ml/train_model.py
   ```
   This will create:
   - `models/rf_model.joblib` - Trained Random Forest model
   - `models/symptom_names.joblib` - Symptom names mapping

6. **Run the Flask application:**
   ```bash
   python app.py
   ```

7. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

## Usage

1. **Select Symptoms**: Check all symptoms you are experiencing from the provided list
2. **Predict Disease**: Click the "Predict Disease" button
3. **View Results**: 
   - See the predicted disease with confidence percentage
   - Get recommended medicines/actions
   - Review important medical disclaimers

## API Endpoints

### GET `/`
Returns the main UI page

**Response:** HTML page

### GET `/api/symptoms`
Returns list of available symptoms

**Response:**
```json
{
  "symptoms": [
    "fever",
    "cough",
    "headache",
    "sore_throat",
    "fatigue",
    "chest_pain",
    "nausea",
    "vomiting",
    "shortness_of_breath",
    "body_ache"
  ]
}
```

### POST `/predict`
Predicts disease based on selected symptoms

**Request Body:**
```json
{
  "symptoms": ["fever", "cough", "body_ache"]
}
```

**Response:**
```json
{
  "disease": "Flu",
  "confidence": 87.5,
  "medicines": [
    "Oseltamivir (Tamiflu)",
    "Ibuprofen",
    "Acetaminophen",
    "Rest & Fluids"
  ],
  "selected_symptoms": ["fever", "cough", "body_ache"]
}
```

## Model Details

### Training Process
- **Algorithm**: Random Forest Classifier
- **Number of Estimators**: 100 trees
- **Max Depth**: 10
- **Training Data**: Dummy dataset with 20 samples
- **Features**: 10 binary symptom features
- **Classes**: 4 disease types

### Feature Engineering
Each symptom is represented as a binary feature (0 or 1):
- 1 = Symptom present
- 0 = Symptom absent

## Customization

### Adding More Symptoms

1. **Edit `ml/train_model.py`:**
   - Add new symptoms to `symptom_names` list
   - Update `symptoms_data` array with new features
   - Retrain the model

### Adding More Diseases

1. **Edit `ml/train_model.py`:**
   - Add disease data to training dataset
   - Update `DISEASE_MEDICINES` in `app.py`

### Updating Recommended Medicines

Edit `DISEASE_MEDICINES` dictionary in `app.py`:
```python
DISEASE_MEDICINES = {
    'Your_Disease': ['Medicine 1', 'Medicine 2', ...],
    ...
}
```

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Machine Learning**: scikit-learn (Random Forest)
- **Data Processing**: pandas, numpy
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **CORS**: Flask-CORS for cross-origin requests
- **Model Serialization**: joblib

## Important Medical Disclaimer

⚠️ **DISCLAIMER**: This application is for educational and informational purposes only. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult with a qualified healthcare provider before making any health decisions.

The AI predictions are based on a simplified model trained on dummy data and should never be relied upon for actual medical diagnosis.

## Running Automated Tests

To verify endpoints and model predictions:

```powershell
pytest tests/test_app.py
```

All tests should pass. If you see import errors, ensure you are in the project root and the virtual environment is activated.

## Model Retraining

If you update the training script or want to retrain the model:

```powershell
python ml\train_model.py
```

## Troubleshooting
- If you see `ModuleNotFoundError: No module named 'app'` during tests, make sure you run pytest from the project root.
- If you get a `FileNotFoundError` for the model, run the training script first.
- For PowerShell execution policy errors, run:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  venv\Scripts\Activate.ps1
  ```

## API Endpoint Testing

You can test the API endpoints using Python or PowerShell:

```powershell
# Get symptoms
Invoke-RestMethod -Uri 'http://localhost:5000/api/symptoms'

# Predict disease
Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/predict' -ContentType 'application/json' -Body (@{symptoms=@('fever','cough')} | ConvertTo-Json)
```

---

**Note**: This is an educational project. Always consult with medical professionals for accurate health information.
