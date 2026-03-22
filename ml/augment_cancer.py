import pandas as pd
import numpy as np

def augment():
    df = pd.read_csv('Final_Combined_Dataset_V3.csv')
    cols = df.columns
    print(f"Original shape: {df.shape}")

    new_data = []

    # Breast Cancer
    for _ in range(500):
        row = {c: 0 for c in cols}
        row['diseases'] = 'breast cancer'
        row['lump or mass of breast'] = 1
        row['bleeding or discharge from nipple'] = 1
        row['skin growth'] = 1
        row['fatigue'] = np.random.choice([0, 1])
        row['recent weight loss'] = np.random.choice([0, 1])
        new_data.append(row)

    # Prostate Cancer
    for _ in range(500):
        row = {c: 0 for c in cols}
        row['diseases'] = 'prostate cancer'
        row['painful urination'] = 1
        row['blood in urine'] = 1
        row['symptoms of prostate'] = 1
        row['fatigue'] = np.random.choice([0, 1])
        new_data.append(row)

    # Colorectal Cancer
    for _ in range(500):
        row = {c: 0 for c in cols}
        row['diseases'] = 'colorectal cancer'
        row['blood in stool'] = 1
        row['diarrhea'] = np.random.choice([0, 1])
        row['constipation'] = np.random.choice([0, 1])
        row['lower abdominal pain'] = 1
        row['recent weight loss'] = 1
        new_data.append(row)

    # Lung Cancer
    for _ in range(500):
        row = {c: 0 for c in cols}
        row['diseases'] = 'lung cancer'
        row['cough'] = 1
        row['shortness of breath'] = 1
        row['sharp chest pain'] = 1
        row['hoarse voice'] = np.random.choice([0, 1])
        row['fatigue'] = 1
        new_data.append(row)

    df_new = pd.DataFrame(new_data)
    df_final = pd.concat([df, df_new], ignore_index=True)
    print(f"New shape: {df_final.shape}")
    
    df_final.to_csv('Final_Combined_Dataset_V3.csv', index=False)
    print("Dataset updated with cancer symptoms.")

if __name__ == "__main__":
    augment()
