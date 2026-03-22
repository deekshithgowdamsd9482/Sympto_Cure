import pandas as pd

chunk_size = 10000
search_diseases = ['influenza', 'common cold', 'bronchitis', 'pneumonia']

for chunk in pd.read_csv('Final_Combined_Dataset_V3.csv', chunksize=chunk_size):
    disease_col = chunk.columns[0]
    for target in search_diseases:
        matches = chunk[chunk[disease_col].str.contains(target, case=False, na=False)]
        if not matches.empty:
            unique_diseases = matches[disease_col].unique()
            for ud in unique_diseases:
                rows = matches[matches[disease_col] == ud]
                print(f"Disease: {ud} ({len(rows)} rows)")
                symptoms = ['fever', 'cough', 'ache all over', 'feeling cold', 'body ache']
                for s in symptoms:
                    cols = [c for c in chunk.columns if s.lower() in c.lower()]
                    for c in cols:
                        print(f"  {c}: {rows[c].mean():.2f}")
    # Don't break, check all chunks
