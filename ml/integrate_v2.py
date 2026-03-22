import pandas as pd
import numpy as np
import os

def integrate():
    # Paths
    MAIN_DATASET = 'Final_Combined_Dataset.csv'
    ARCHIVE4_TRAIN = 'ml/data_4/Training.csv'
    OUTPUT_DATASET = 'Final_Combined_Dataset_V2.csv'

    print("Loading current combined dataset...")
    df_main = pd.read_csv(MAIN_DATASET)
    main_cols = list(df_main.columns)
    print(f"Main dataset loaded: {df_main.shape}")

    print("Loading archive 4 dataset...")
    df_new = pd.read_csv(ARCHIVE4_TRAIN)
    # Remove 'Unnamed: 133' if exists
    if 'Unnamed: 133' in df_new.columns:
        df_new = df_new.drop('Unnamed: 133', axis=1)
    print(f"Archive 4 dataset loaded: {df_new.shape}")

    # Map symptoms from Archive 4 to Main
    # We will use a fuzzy mapping or direct mapping where obvious
    mapping = {
        'itching': 'itching of skin',
        'skin_rash': 'skin rash',
        'continuous_sneezing': 'sneezing',
        'shivering': 'chills',
        'chills': 'chills',
        'joint_pain': 'joint pain',
        'stomach_pain': 'upper abdominal pain',
        'acidity': 'heartburn',
        'vomiting': 'vomiting',
        'fatigue': 'fatigue',
        'weight_gain': 'weight gain',
        'anxiety': 'anxiety and nervousness',
        'weight_loss': 'recent weight loss',
        'lethargy': 'fatigue',
        'cough': 'cough',
        'high_fever': 'fever',
        'breathlessness': 'difficulty breathing',
        'sweating': 'sweating',
        'indigestion': 'feeling ill', # Close enough
        'headache': 'headache',
        'nausea': 'nausea',
        'loss_of_appetite': 'decreased appetite',
        'back_pain': 'back pain',
        'constipation': 'constipation',
        'abdominal_pain': 'upper abdominal pain',
        'diarrhoea': 'diarrhea',
        'mild_fever': 'fever',
        'swelled_lymph_nodes': 'swollen lymph nodes',
        'malaise': 'feeling ill',
        'phlegm': 'pus in sputum',
        'chest_pain': 'sharp chest pain',
        'dizziness': 'dizziness',
        'obesity': 'weight gain',
        'swollen_legs': 'leg swelling',
        'excessive_hunger': 'excessive appetite',
        'muscle_weakness': 'muscle weakness',
        'stiff_neck': 'neck stiffness or tightness',
        'loss_of_balance': 'problems with movement',
        'depression': 'depression',
        'irritability': 'emotional symptoms',
        'muscle_pain': 'muscle pain',
        'red_spots_over_body': 'skin rash',
        'belly_pain': 'lower abdominal pain',
        'abnormal_menstruation': 'unpredictable menstruation',
        'increased_appetite': 'excessive appetite',
        'polyuria': 'polyuria',
        'family_history': None, # No direct mapping
        'palpitations': 'palpitations'
    }

    new_rows = []
    for _, row in df_new.iterrows():
        new_row = {col: 0 for col in main_cols}
        new_row['diseases'] = row['prognosis'].lower().strip()
        
        for new_col, main_col in mapping.items():
            if main_col and main_col in new_row:
                if row[new_col] == 1:
                    new_row[main_col] = 1
        
        new_rows.append(new_row)

    df_new_processed = pd.DataFrame(new_rows)
    print(f"Processed archive 4 rows: {df_new_processed.shape}")

    # Combine
    df_combined = pd.concat([df_main, df_new_processed], ignore_index=True)
    print(f"Final combined dataset shape: {df_combined.shape}")

    # Save
    df_combined.to_csv(OUTPUT_DATASET, index=False)
    print(f"✓ Saved combined dataset to {OUTPUT_DATASET}")

if __name__ == "__main__":
    integrate()
