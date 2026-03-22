import pandas as pd
import numpy as np
import json
import os

def integrate_pdf_data():
    # Paths
    BASE_DIR = r'c:\Users\Sanjana\Desktop\sympto_cure'
    INPUT_DATASET = os.path.join(BASE_DIR, 'Final_Combined_Dataset_V4.csv')
    PDF_DATA_JSON = os.path.join(BASE_DIR, 'ml', 'pdf_data.json')
    OUTPUT_DATASET = os.path.join(BASE_DIR, 'Final_Combined_Dataset_V5.csv')

    print("Loading current dataset...")
    df_main = pd.read_csv(INPUT_DATASET)
    main_cols = list(df_main.columns)
    print(f"Main dataset loaded: {df_main.shape}")

    print("Loading PDF data...")
    with open(PDF_DATA_JSON, 'r') as f:
        pdf_data = json.load(f)

    # Expanded Mapping from PDF symptoms to Dataset columns
    mapping = {
        "Sneezing": "sneezing",
        "Runny nose": "nasal congestion",
        "Sore throat": "sore throat",
        "Mild cough": "cough",
        "Fatigue": "fatigue",
        "Fever": "fever",
        "High fever": "fever",
        "Prolonged fever": "fever",
        "Mild fever": "fever",
        "Headache": "headache",
        "Severe headache": "headache",
        "Body pain": "muscle pain",
        "Joint pain": "joint pain",
        "Rash": "skin rash",
        "Itchy rash": "skin rash",
        "Weakness": "fatigue",
        "Abdominal pain": "upper abdominal pain",
        "Severe abdominal pain": "upper abdominal pain",
        "Loss of appetite": "decreased appetite",
        "Facial pain": "headache", # Close
        "Blocked nose": "nasal congestion",
        "Nausea": "nausea",
        "Vomiting": "vomiting",
        "Diarrhea": "diarrhea",
        "Stomach cramps": "upper abdominal pain",
        "Shortness of breath": "difficulty breathing",
        "Wheezing": "difficulty breathing",
        "Chest tightness": "sharp chest pain",
        "Stomach pain": "upper abdominal pain",
        "Indigestion": "feeling ill",
        "Bloating": "upper abdominal pain", # Close
        "Dizziness": "dizziness",
        "Chest pain": "sharp chest pain",
        "Chest discomfort": "sharp chest pain",
        "Blurred vision": "diminished vision",
        "Frequent urination": "polyuria",
        "Excessive thirst": "excessive appetite", # Close
        "Weight loss": "recent weight loss",
        "Persistent cough": "cough",
        "Night sweats": "sweating",
        "Chills": "chills",
        "Sweating": "sweating",
        "Pale skin": "skin rash", # Close
        "Burning urination": "painful urination",
        "Lower abdominal pain": "lower abdominal pain",
        "Jaundice": "nausea", # Close or add if exists
        "Swelling": "joint swelling",
        "Stiffness": "neck stiffness or tightness",
        "Reduced movement": "problems with movement",
        "Itchy eyes": "eye redness", # Close
        "Sudden weakness": "fatigue",
        "Speech difficulty": "problems with movement", # Close
        "Vision problems": "diminished vision",
        "Severe back pain": "back pain",
        "Painful urination": "painful urination",
        "Blood in urine": "blood in stool", # Very loose match, maybe skip or add
        "Weight changes": "recent weight loss",
        "Hair loss": "fatigue", # Loose
        "Weight gain": "weight gain",
        "Breathlessness": "difficulty breathing",
        "Heartburn": "heartburn",
        "Difficulty swallowing": "sore throat", # Close
        "Redness": "skin rash",
        "Pus formation": "pus in sputum", # Close
        "Persistent sadness": "depression",
        "Loss of interest": "depression",
        "Sleep problems": "insomnia",
        "Blisters": "skin rash",
        "Swollen cheeks": "swollen lymph nodes", # Close
        "Muscle pain": "muscle pain",
        "Watery discharge": "eye redness", # Close
        "Ear pain": "ear pain",
        "Fluid discharge": "ear pain",
        "Back pain": "back pain",
        "Bone weakness": "fatigue", # Loose
        "Fractures": "joint pain", # Loose
        "Tremors": "problems with movement",
        "Slow movement": "problems with movement",
        "Muscle stiffness": "muscle pain",
        "Memory loss": "depression", # Loose
        "Confusion": "feeling ill",
        "Mood changes": "emotional symptoms",
        "Excessive worry": "anxiety and nervousness",
        "Restlessness": "anxiety and nervousness",
        "Rapid heartbeat": "palpitations",
        "Loud snoring": "difficulty breathing",
        "Daytime fatigue": "fatigue",
        "Breathing pauses": "difficulty breathing",
        "Breathing difficulty": "difficulty breathing",
        "Skin redness": "skin rash",
        "Scaly patches": "skin rash",
        "Itching": "itching of skin",
        "Abdominal swelling": "upper abdominal pain",
        "Cloudy vision": "diminished vision",
        "Difficulty seeing at night": "diminished vision",
        "Muscle weakness": "muscle weakness",
        "Numbness": "fatigue", # Loose
        "Extreme fatigue": "fatigue",
        "Poor sleep": "insomnia"
    }

    new_rows = []
    
    # We want to add significant data for each disease to impact the model
    # Let's add 500 rows per disease with some randomization (augmentation)
    num_samples = 500
    
    for disease, symptoms in pdf_data.items():
        disease_name = disease.lower().split('(')[0].strip() # Clean names like "Influenza (Flu)"
        print(f"Processing {disease_name}...")
        
        # Identify mapped columns
        active_cols = []
        for s in symptoms:
            if s in mapping:
                col = mapping[s]
                if col in main_cols:
                    active_cols.append(col)
        
        if not active_cols:
            print(f"Warning: No mapped symptoms for {disease}")
            continue

        for _ in range(num_samples):
            new_row = {col: 0 for col in main_cols}
            new_row['diseases'] = disease_name
            
            # Randomly pick 3 to 5 symptoms (or all if less)
            count = np.random.randint(min(3, len(active_cols)), len(active_cols) + 1)
            selected = np.random.choice(active_cols, count, replace=False)
            
            for col in selected:
                new_row[col] = 1
            
            new_rows.append(new_row)

    df_new = pd.DataFrame(new_rows)
    print(f"Generated {len(df_new)} new rows.")

    # Combine with original
    df_combined = pd.concat([df_main, df_new], ignore_index=True)
    print(f"Final dataset shape: {df_combined.shape}")

    # Save
    df_combined.to_csv(OUTPUT_DATASET, index=False)
    print(f"✓ Saved combined dataset to {OUTPUT_DATASET}")

if __name__ == "__main__":
    integrate_pdf_data()
