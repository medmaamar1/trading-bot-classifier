import json
import joblib
import pandas as pd
import numpy as np

class BotDetector:
    def __init__(self, model_path, feature_info_path):
        self.model = joblib.load(model_path)
        with open(feature_info_path, 'r') as f:
            self.feature_info = json.load(f)
        self.required_features = self.feature_info['required_features']
        self.label_map_inv = {v: k for k, v in self.feature_info['label_map'].items()}
    
    def preprocess(self, input_data):
        # Ensure all required features are present
        for feature in self.required_features:
            if feature not in input_data:
                raise ValueError(f"Missing feature: {feature}")
        
        # Create feature array in correct order
        features = [input_data[feature] for feature in self.required_features]
        return np.array(features).reshape(1, -1)
    
    def predict(self, input_data):
        # Preprocess input
        X = self.preprocess(input_data)
        
        # Make prediction
        proba = self.model.predict_proba(X)[0]
        prediction = self.model.predict(X)[0]
        
        # Create human-readable results
        results = {
            "prediction": self.label_map_inv.get(prediction, "unknown"),
            "confidence": float(proba.max()),
            "probabilities": {
                self.label_map_inv.get(i, f"class_{i}"): float(prob)
                for i, prob in enumerate(proba)
            }
        }
        return results

# Example usage
if __name__ == "__main__":
    # Load model
    detector = BotDetector(
        model_path='bot_detection_model.pkl',
        feature_info_path='feature_info.json'
    )
    
    # Load example input
    with open('example_input.json', 'r') as f:
        input_data = json.load(f)
    
    # Make prediction
    results = detector.predict(input_data)
    print("\nPrediction Results:")
    print(json.dumps(results, indent=2))
