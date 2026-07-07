

import os
import json
import pickle
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, MultiLabelBinarizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE   = os.path.dirname(__file__)
DATA   = os.path.join(BASE, 'data', 'career_data.csv')
MODEL_DIR = os.path.join(BASE, 'model')
os.makedirs(MODEL_DIR, exist_ok=True)

print("=" * 60)
print("  AI Career Recommender — Model Training")
print("=" * 60)

print("\n[1/5] Loading dataset...")
df = pd.read_csv(DATA)
print(f"      ✅ Loaded {len(df)} records, {df.shape[1]} columns")
print(f"      Columns: {df.columns.tolist()}")
print(f"      Unique careers: {df['Recommended_Career'].nunique()}")

print("\n[2/5] Engineering features...")


edu_map = {"Bachelor's": 0, "Master's": 1, "PhD": 2}
df['Education_Enc'] = df['Education'].map(edu_map)


mlb_skills = MultiLabelBinarizer()
skills_matrix = mlb_skills.fit_transform(
    df['Skills'].str.split(';').apply(lambda x: [s.strip() for s in x])
)

# Interests → Multi-hot vector
mlb_interests = MultiLabelBinarizer()
interests_matrix = mlb_interests.fit_transform(
    df['Interests'].str.split(';').apply(lambda x: [s.strip() for s in x])
)

le_career = LabelEncoder()
y = le_career.fit_transform(df['Recommended_Career'])

X = np.hstack([
    df[['Age', 'Education_Enc']].values,
    skills_matrix,
    interests_matrix
])

print(f"      ✅ Feature matrix shape: {X.shape}")
print(f"         Age + Education: 2 features")
print(f"         Skills (multi-hot): {skills_matrix.shape[1]} features")
print(f"         Interests (multi-hot): {interests_matrix.shape[1]} features")

print("\n[3/5] Splitting dataset (80% train / 20% test)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"      ✅ Train: {X_train.shape[0]} samples | Test: {X_test.shape[0]} samples")

print("\n[4/5] Training Random Forest Classifier (200 trees)...")
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=15,
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    n_jobs=-1        # use all CPU cores
)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
acc    = accuracy_score(y_test, y_pred)
print(f"\n      ✅ Test Accuracy : {acc*100:.2f}%")
print(f"\n      Classification Report (first 20 classes shown):")
print(classification_report(
    y_test, y_pred,
    target_names=le_career.classes_,
    zero_division=0
)[:1600])

print("[5/5] Saving model artifacts to ./model/ ...")

with open(os.path.join(MODEL_DIR, 'rf_model.pkl'),       'wb') as f: pickle.dump(model,        f)
with open(os.path.join(MODEL_DIR, 'mlb_skills.pkl'),     'wb') as f: pickle.dump(mlb_skills,   f)
with open(os.path.join(MODEL_DIR, 'mlb_interests.pkl'),  'wb') as f: pickle.dump(mlb_interests,f)
with open(os.path.join(MODEL_DIR, 'le_career.pkl'),      'wb') as f: pickle.dump(le_career,    f)
with open(os.path.join(MODEL_DIR, 'edu_map.pkl'),        'wb') as f: pickle.dump(edu_map,      f)

metadata = {
    "all_skills"   : list(mlb_skills.classes_),
    "all_interests": list(mlb_interests.classes_),
    "all_careers"  : list(le_career.classes_),
    "accuracy"     : float(acc),
    "n_estimators" : 200,
    "train_samples": int(X_train.shape[0]),
    "test_samples" : int(X_test.shape[0]),
    "feature_count": int(X.shape[1]),
}
with open(os.path.join(MODEL_DIR, 'metadata.json'), 'w') as f:
    json.dump(metadata, f, indent=2)

print("\n      Saved files:")
for fname in os.listdir(MODEL_DIR):
    size = os.path.getsize(os.path.join(MODEL_DIR, fname))
    print(f"        ✅  model/{fname}  ({size/1024:.1f} KB)")

print("\n" + "=" * 60)
print(f"  Training complete!  Accuracy = {acc*100:.2f}%")
print("  Run: python app.py   →   http://127.0.0.1:5000")
print("=" * 60)
