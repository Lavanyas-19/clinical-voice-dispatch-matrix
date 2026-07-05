import os
import json
import joblib
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "triage_rf_model.joblib")

class RandomForestTriageModel:
    """
    Class wrapper expected by the orchestration pipeline layer to 
    handle loading and execution of scikit-learn binary weights.
    """
    def __init__(self):
        # Automatically load model configuration or keep path bounds ready
        pass

    def predict_triage_tier(self, data: dict):
        """
        Proxy routing wrapper mapping incoming pipeline dictionary payloads 
        directly onto the underlying structural parameter evaluator method.
        """
        age = int(data.get("age", 0))
        systolic_bp = int(data.get("systolic_bp", 120))
        diastolic_bp = int(data.get("diastolic_bp", 80))
        symptom_count = int(data.get("symptom_count", 1))
        
        return self.evaluate_patient_triage_tier(age, systolic_bp, diastolic_bp, symptom_count)

    def evaluate_patient_triage_tier(self, age: int, systolic_bp: int, diastolic_bp: int, symptom_count: int):
        """
        Loads the serialized Random Forest binary model weights to dynamically
        predict clinical classification tiers from incoming structural metrics.
        """
        try:
            # Safety contingency check if the model file is missing or unreadable
            if not os.path.exists(MODEL_PATH):
                print(f"⚠️ Core machine learning weights vector not located at: {MODEL_PATH}")
                print("Executing standard deterministic threshold logic fallback.")
                return self._calculate_fallback_triage(age, systolic_bp, diastolic_bp, symptom_count, is_missing=True)

            # Extract and deserialize scikit-learn binary ensemble matrices
            trained_forest_model = joblib.load(MODEL_PATH)

            # Format incoming metrics into a 2D numpy array shape [1, 4]
            feature_vector = np.array([[age, systolic_bp, diastolic_bp, symptom_count]])

            # Generate target prediction matrix flags (0 = ROUTINE, 1 = URGENT)
            prediction_array = trained_forest_model.predict(feature_vector)
            probability_matrix = trained_forest_model.predict_proba(feature_vector)

            assigned_prediction_flag = int(prediction_array[0])
            confidence_weight_score = probability_matrix[0][assigned_prediction_flag]

            # Map binary keys back to matching structural string literals expected by React
            predicted_tier_label = "URGENT" if assigned_prediction_flag == 1 else "ROUTINE"

            return {
                "predicted_tier": predicted_tier_label,
                "confidence_score": f"{round(confidence_weight_score * 100, 1)}%",
                "extracted_features": {
                    "age": age,
                    "systolic_bp": systolic_bp,
                    "diastolic_bp": diastolic_bp,
                    "symptom_count": symptom_count
                }
            }

        except Exception as error_trace:
            print(f"❌ Core classifier pipeline exception encountered: {str(error_trace)}")
            return self._calculate_fallback_triage(age, systolic_bp, diastolic_bp, symptom_count, is_missing=False)

    def _calculate_fallback_triage(self, age: int, systolic_bp: int, diastolic_bp: int, symptom_count: int, is_missing: bool = False):
        """
        Algorithmic heuristic fallback block protecting server runtime operations.
        """
        if systolic_bp >= 140 or diastolic_bp >= 90 or symptom_count >= 4 or age >= 65:
            tier = "URGENT"
            confidence_label = "85.0% (Fallback Engine)"
        else:
            tier = "ROUTINE"
            confidence_label = "90.0% (Fallback Engine)"

        tag_prefix = " [File Missing]" if is_missing else " [Pipeline Exception]"

        return {
            "predicted_tier": tier,
            "confidence_score": confidence_label + tag_prefix,
            "extracted_features": {
                "age": age,
                "systolic_bp": systolic_bp,
                "diastolic_bp": diastolic_bp,
                "symptom_count": symptom_count
            }
        }


# Standalone functional microservice mapping fallback link
def evaluate_patient_triage_tier(age: int, systolic_bp: int, diastolic_bp: int, symptom_count: int):
    model_instance = RandomForestTriageModel()
    return model_instance.evaluate_patient_triage_tier(age, systolic_bp, diastolic_bp, symptom_count)