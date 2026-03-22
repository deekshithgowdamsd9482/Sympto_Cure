import pandas as pd
import numpy as np
import os

def integrate():
    # Paths
    MAIN_DATASET = 'Final_Augmented_dataset_Diseases_and_Symptoms.csv'
    NEW_DATASET = 'ml/data/Disease_symptom_and_patient_profile_dataset.csv'
    OUTPUT_DATASET = 'Final_Combined_Dataset.csv'

    print("Loading main dataset...")
    df_main = pd.read_csv(MAIN_DATASET)
    print(f"Main dataset loaded: {df_main.shape}")

    print("Loading new dataset...")
    df_new = pd.read_csv(NEW_DATASET)
    print(f"New dataset loaded: {df_new.shape}")

    # 1. Filter for Positive outcomes
    df_new = df_new[df_new['Outcome Variable'] == 'Positive'].copy()
    print(f"Positive cases in new dataset: {len(df_new)}")

    # 2. Normalize disease names
    df_new['Disease'] = df_new['Disease'].str.lower().str.strip()
    df_main['diseases'] = df_main['diseases'].str.lower().str.strip()

    # 3. Map symptoms
    # New dataset columns: Fever, Cough, Fatigue, Difficulty Breathing
    # Main dataset columns: fever, cough, fatigue, difficulty breathing
    
    symptom_map = {
        'Fever': 'fever',
        'Cough': 'cough',
        'Fatigue': 'fatigue',
        'Difficulty Breathing': 'difficulty breathing'
    }

    # Create a New DataFrame with the same columns as df_main
    new_rows = []
    main_cols = list(df_main.columns)
    
    for _, row in df_new.iterrows():
        new_row = {col: 0 for col in main_cols}
        new_row['diseases'] = row['Disease']
        
        for new_col, main_col in symptom_map.items():
            if main_col in new_row:
                new_row[main_col] = 1 if row[new_col] == 'Yes' else 0
        
        new_rows.append(new_row)

    df_new_processed = pd.DataFrame(new_rows)
    print(f"Processed new rows: {df_new_processed.shape}")

    # 4. Combine
    df_combined = pd.concat([df_main, df_new_processed], ignore_index=True)
    print(f"Combined dataset shape: {df_combined.shape}")

    # 5. Save
    df_combined.to_csv(OUTPUT_DATASET, index=False)
    print(f"✓ Saved combined dataset to {OUTPUT_DATASET}")

if __name__ == "__main__":
    integrate()
