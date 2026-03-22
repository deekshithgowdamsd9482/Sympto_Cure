import requests
import json

url = "http://127.0.0.1:5001/predict"
# We need to be logged in, so we might need to bypass or use a session
# But for a quick test, let's just see if we can call the internal logic

def test_prediction():
    from app import app, model, symptom_names, SYMPTOM_MAP
    import numpy as np
    import joblib
    import os

    MODELS_DIR = 'models'
    le = joblib.load(os.path.join(MODELS_DIR, 'label_encoder.joblib'))

    selected_symptoms = ['cough', 'fever', 'body pain', 'cold']
    
    # Create feature vector
    feature_vector = np.zeros(len(symptom_names))
    symptom_names_lower = [s.lower() for s in symptom_names]
    
    for symptom in selected_symptoms:
        mapped_symptom = SYMPTOM_MAP.get(symptom.lower(), symptom.lower())
        if mapped_symptom in symptom_names_lower:
            idx = symptom_names_lower.index(mapped_symptom)
            feature_vector[idx] = 1
            print(f"Mapped '{symptom}' -> '{mapped_symptom}' (Found)")
        else:
            print(f"Mapped '{symptom}' -> '{mapped_symptom}' (NOT Found)")

    feature_vector = feature_vector.reshape(1, -1)
    
    # Predict
    probabilities = model.predict_proba(feature_vector)[0]
    top_indices = np.argsort(probabilities)[-5:][::-1]
    
    print("\nTop Predictions:")
    for i in top_indices:
        name = le.inverse_transform([i])[0]
        prob = probabilities[i]
        print(f"{name}: {prob:.4f}")

if __name__ == "__main__":
    test_prediction()
