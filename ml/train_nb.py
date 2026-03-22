import pandas as pd
import numpy as np
import joblib
import json
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.naive_bayes import BernoulliNB
from sklearn.metrics import accuracy_score

DATASET_PATH = 'Final_Combined_Dataset_V3.csv'
MODELS_DIR = 'models'

def train_nb_model():
    print("Loading data (sampling 35k rows for diversity)...")
    df = pd.read_csv(DATASET_PATH).sample(n=min(100000, 503997), random_state=42)
    df = df.fillna(0) # Safety
    
    counts = df['diseases'].value_counts()
    valid = counts[counts >= 5].index
    df = df[df['diseases'].isin(valid)]
    print(f"Training on {len(df)} rows across {len(valid)} diseases...")

    X = df.drop('diseases', axis=1)
    y = df['diseases']
    
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    feature_names = list(X.columns)

    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.1, random_state=42)

    print("Starting training fit...")
    model = BernoulliNB(alpha=0.001)
    model.fit(X_train, y_train)

    print("Fitting done. Predicting...")
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {acc:.4f}")

    if not os.path.exists(MODELS_DIR):
        print(f"Creating directory {MODELS_DIR}...")
        os.makedirs(MODELS_DIR)

    print("Saving models...")
    joblib.dump(model, os.path.join(MODELS_DIR, 'best_nb_symptocure_v3.joblib'))
    joblib.dump(le, os.path.join(MODELS_DIR, 'label_encoder.joblib'))
    joblib.dump(feature_names, os.path.join(MODELS_DIR, 'feature_names.joblib'))
    
    with open(os.path.join(MODELS_DIR, 'model_metadata.json'), 'w') as f:
        json.dump({'model': 'BernoulliNB', 'accuracy': acc}, f)
    print("✓ Model trained successfully.")

if __name__ == "__main__":
    train_nb_model()
