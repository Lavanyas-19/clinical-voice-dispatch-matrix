import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

def generate_triage_model():
    # 1. Target the 'apps/reasoning_engine/ml_core' directory to place the file
    target_dir = os.path.join("apps", "reasoning_engine", "ml_core")
    os.makedirs(target_dir, exist_ok=True)
    
    model_output_path = os.path.join(target_dir, "triage_model.joblib")
    
    print("Initializing local machine learning data vectors...")
    
    # 2. Synthetic Training Feature Matrix
    # Layout matches what the backend parses: [Age, Systolic_BP, Diastolic_BP, Symptom_Count]
    X_train = np.array([
        [65, 155, 98, 4],   # Patient A: High age, High BP, multiple symptoms -> URGENT (1)
        [22, 115, 72, 1],   # Patient B: Young, Normal BP, few symptoms       -> ROUTINE (0)
        [72, 162, 102, 5],  # Patient C: Elderly, Critical BP, high symptoms  -> URGENT (1)
        [28, 120, 80, 2],   # Patient D: Young, Normal BP, mild symptoms       -> ROUTINE (0)
        [45, 138, 88, 3],   # Patient E: Middle-age, Elevated BP, mod symptoms -> URGENT (1)
        [19, 110, 68, 1]    # Patient F: Young, Stable metrics, low symptoms   -> ROUTINE (0)
    ])
    
    # 3. Target Labels Matrix: 0 = ROUTINE, 1 = URGENT
    y_train = np.array([1, 0, 1, 0, 1, 0])
    
    print("Training the Clinical Random Forest Classifier module...")
    
    # 4. Instantiate and fit the model ensemble layers
    model = RandomForestClassifier(n_estimators=15, random_state=42)
    model.fit(X_train, y_train)
    
    print("Serializing and exporting binary weight matrices...")
    
    # 5. Serialize and dump using joblib
    joblib.dump(model, model_output_path)
    
    print("\n" + "="*60)
    print(f"🎉 SUCCESS: Triage model file successfully compiled!")
    print(f"📍 Location: {model_output_path}")
    print("="*60)

if __name__ == "__main__":
    generate_triage_model()