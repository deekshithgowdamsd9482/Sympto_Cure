import joblib
import os

MODELS_DIR = 'models'

try:
    symptom_names = joblib.load(os.path.join(MODELS_DIR, 'feature_names.joblib'))
    label_encoder = joblib.load(os.path.join(MODELS_DIR, 'label_encoder.joblib'))
    
    print(f"Number of symptoms: {len(symptom_names)}")
    print("First 20 symptoms:", symptom_names[:20])
    
    print(f"Number of diseases: {len(label_encoder.classes_)}")
    print("First 20 diseases:", label_encoder.classes_[:20])
    
    # Check for asthma
    asthma_matches = [d for d in label_encoder.classes_ if 'asthma' in d.lower()]
    print("Asthma matches:", asthma_matches)
    
    # Check for cough, fever, body pain, cold
    search_symptoms = ['cough', 'fever', 'body pain', 'cold', 'ache all over', 'muscle pain']
    for s in search_symptoms:
        matches = [sn for sn in symptom_names if s.lower() in sn.lower()]
        print(f"Matches for '{s}':", matches)

except Exception as e:
    print(f"Error: {e}")
