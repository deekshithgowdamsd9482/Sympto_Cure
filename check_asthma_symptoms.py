import pandas as pd

# Since the file is huge, we'll read it in chunks to avoid memory issues
chunk_size = 10000
target_disease = 'bronchial asthma'

found = False
for chunk in pd.read_csv('Final_Combined_Dataset_V3.csv', chunksize=chunk_size):
    # The first column seems to be the disease name based on the previous output
    disease_col = chunk.columns[0]
    matches = chunk[chunk[disease_col] == target_disease]
    if not matches.empty:
        print(f"Found {len(matches)} rows for {target_disease}")
        # Check if 'fever' or 'cough' is high for this disease
        symptoms = ['fever', 'cough', 'ache all over', 'feeling cold']
        for s in symptoms:
            if s in chunk.columns:
                print(f"Mean for {s}: {matches[s].mean()}")
            else:
                # Try search for similar column names
                similar = [c for c in chunk.columns if s.lower() in c.lower()]
                print(f"Similar to {s}: {similar}")
                for sim in similar:
                    print(f"Mean for {sim}: {matches[sim].mean()}")
        found = True
        break

if not found:
    print(f"Disease {target_disease} not found. Checking for 'asthma'...")
    target_disease = 'asthma'
    for chunk in pd.read_csv('Final_Combined_Dataset_V3.csv', chunksize=chunk_size):
        disease_col = chunk.columns[0]
        matches = chunk[chunk[disease_col] == target_disease]
        if not matches.empty:
            print(f"Found {len(matches)} rows for {target_disease}")
            symptoms = ['fever', 'cough', 'ache all over', 'feeling cold']
            for s in symptoms:
                if s in chunk.columns:
                    print(f"Mean for {s}: {matches[s].mean()}")
                else:
                    similar = [c for c in chunk.columns if s.lower() in c.lower()]
                    print(f"Similar to {s}: {similar}")
                    for sim in similar:
                        print(f"Mean for {sim}: {matches[sim].mean()}")
            found = True
            break
