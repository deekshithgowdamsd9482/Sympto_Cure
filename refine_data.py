import pandas as pd
import numpy as np

DATASET_PATH = 'Final_Combined_Dataset_V3.csv'
OUTPUT_PATH = 'Final_Combined_Dataset_V4.csv'

print("Loading dataset for refinement...")
df = pd.read_csv(DATASET_PATH)
print(f"Loaded {len(df)} rows.")

# 1. Fix Asthma: Remove fever (it's medically incorrect for simple asthma)
asthma_mask = df['diseases'].str.contains('asthma', case=False, na=False)
if 'fever' in df.columns:
    print(f"Removing fever from {asthma_mask.sum()} asthma rows...")
    df.loc[asthma_mask, 'fever'] = 0

# 2. Enrich Common Cold and Flu/Influenza if they are missing key symptoms
# Common cold: cough, fever (often mild), feeling cold, sneezing, runny nose, sore throat
cold_mask = df['diseases'].str.contains('common cold', case=False, na=False)
flu_mask = df['diseases'].str.contains('flu|influenza', case=False, na=False)

# List of symptoms to ensure they have (probabilistically or fixed)
# For simplicity, we'll set them to 1 for these conditions if they are 0 in many rows
# to make the model more robust to user input terms like 'cold' and 'body pain'

symptom_groups = {
    'common cold': (cold_mask, ['cough', 'fever', 'feeling cold', 'sneezing', 'runny nose', 'sore throat']),
    'flu': (flu_mask, ['cough', 'fever', 'feeling cold', 'ache all over', 'fatigue', 'headache'])
}

for name, (mask, symptoms) in symptom_groups.items():
    print(f"Enriching {name} ({mask.sum()} rows)...")
    for s in symptoms:
        if s in df.columns:
            # Set to 1 for approximately 80% of rows if it's currently very low
            current_mean = df.loc[mask, s].mean()
            if current_mean < 0.3:
                print(f"  Increasing '{s}' frequency for {name} (was {current_mean:.2f})")
                # Randomly set some to 1
                indices = df[mask].index
                # Set 80% to 1
                to_set = np.random.choice(indices, int(0.8 * len(indices)), replace=False)
                df.loc[to_set, s] = 1

print("Saving refined dataset...")
df.to_csv(OUTPUT_PATH, index=False)
print(f"✓ Saved to {OUTPUT_PATH}")
