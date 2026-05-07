import joblib
import pandas as pd
import numpy as np
import os
from preprocessing.preprocessor import DataPreprocessor

class ThreatDetectionEngine:
    def __init__(self):
        self.rf_model = None
        self.iso_model = None
        self.preprocessor = None
        self.load_models()
        
    def load_models(self):
        try:
            self.rf_model = joblib.load('models/random_forest.joblib')
            self.iso_model = joblib.load('models/isolation_forest.joblib')
            self.preprocessor = DataPreprocessor.load('models/preprocessor.joblib')
        except Exception as e:
            print(f"Error loading models: {e}. Please run train_models.py first.")
            
    def calculate_threat_score(self, attack_class, is_anomaly):
        """
        Calculates a threat score from 0 to 100 based on attack type and anomaly status.
        """
        base_scores = {
            'Normal': 0,
            'Port Scan': 30,
            'Brute Force': 60,
            'Bot': 70,
            'DDoS': 85,
            'Infiltration': 95
        }
        
        score = base_scores.get(attack_class, 50)
        
        # If it's an anomaly but classified as normal, give it a medium score
        if is_anomaly == -1 and attack_class == 'Normal':
            score = 40
            
        # Add some random variance for realism
        score += np.random.uniform(-5, 5)
        score = max(0, min(100, score))
        return score
        
    def get_threat_level(self, score):
        if score < 20: return 'Low'
        elif score < 60: return 'Medium'
        elif score < 85: return 'High'
        else: return 'Critical'
        
    def process_traffic(self, data_dict):
        """
        Process a single row of data or multiple rows.
        Expects a dictionary or a list of dictionaries.
        """
        if self.rf_model is None:
            self.load_models()
            if self.rf_model is None:
                return []
                
        if isinstance(data_dict, dict):
            df = pd.DataFrame([data_dict])
        else:
            df = pd.DataFrame(data_dict)
            
        # Preprocess
        X_scaled = self.preprocessor.transform(df)
        
        # Predict
        attack_classes = self.rf_model.predict(X_scaled)
        # Isolation Forest: -1 for anomaly, 1 for normal
        anomalies = self.iso_model.predict(X_scaled)
        
        results = []
        for i in range(len(df)):
            score = self.calculate_threat_score(attack_classes[i], anomalies[i])
            level = self.get_threat_level(score)
            
            result = {
                'timestamp': df['Timestamp'].iloc[i] if 'Timestamp' in df.columns else pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
                'classification': attack_classes[i],
                'is_anomaly': bool(anomalies[i] == -1),
                'threat_score': round(score, 2),
                'threat_level': level,
                'raw_data': df.iloc[i].to_dict()
            }
            results.append(result)
            
        return results if len(results) > 1 else results[0]
