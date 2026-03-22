import joblib
import numpy as np
import os

MODELS_DIR = 'models'
model = joblib.load(os.path.join(MODELS_DIR, 'best_rf_symptocure.joblib'))
symptom_names = joblib.load(os.path.join(MODELS_DIR, 'feature_names.joblib'))
le = joblib.load(os.path.join(MODELS_DIR, 'label_encoder.joblib'))

def test(selected):
    vector = np.zeros(len(symptom_names))
    symptom_names_lower = [s.lower() for s in symptom_names]
    for s in selected:
        if s in symptom_names_lower:
            idx = symptom_names_lower.index(s)
            vector[idx] = 1
        else:
            print(f"Symptom not found in model: {s}")
    
    prob = model.predict_proba(vector.reshape(1, -1))[0]
    top_idx = np.argsort(prob)[-5:][::-1]
    print(f"\nResults for: {', '.join(selected)}")
    for i in top_idx:
        print(f"{le.inverse_transform([i])[0]}: {prob[i]*100:.2f}%")

test(['cough', 'diarrhea'])
test(['cough', 'diarrhea', 'ache all over'])
test(['cough', 'diarrhea', 'muscle pain'])
