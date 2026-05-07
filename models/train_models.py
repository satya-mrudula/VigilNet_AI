import os
import sys
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import classification_report, accuracy_score

# Add parent directory to path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataset.data_simulator import generate_simulated_data
from preprocessing.preprocessor import DataPreprocessor
from utils.logger import system_logger

def train_and_evaluate():
    system_logger.info("Starting model training pipeline...")
    
    # 1. Generate data
    data_path = 'dataset/training_data.csv'
    if not os.path.exists(data_path):
        system_logger.info("Generating training data...")
        generate_simulated_data(num_samples=10000, save_path=data_path)
        
    df = pd.read_csv(data_path)
    system_logger.info(f"Loaded dataset with {len(df)} samples.")
    
    # 2. Preprocess data
    preprocessor = DataPreprocessor()
    X_scaled = preprocessor.fit_transform(df)
    y = df['Label']
    
    # Save the preprocessor
    preprocessor.save('models/preprocessor.joblib')
    
    # 3. Train Random Forest (Classification)
    system_logger.info("Training Random Forest classifier...")
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    rf_model.fit(X_scaled, y)
    
    # Evaluate
    y_pred = rf_model.predict(X_scaled)
    acc = accuracy_score(y, y_pred)
    system_logger.info(f"Random Forest Training Accuracy: {acc:.4f}")
    
    # Save Random Forest
    joblib.dump(rf_model, 'models/random_forest.joblib')
    system_logger.info("Random Forest model saved to models/random_forest.joblib")
    
    # 4. Train Isolation Forest (Anomaly Detection)
    # Train on just 'Normal' traffic for true anomaly detection, but here we just train on everything for simplicity
    system_logger.info("Training Isolation Forest for anomaly detection...")
    iso_model = IsolationForest(contamination=0.1, random_state=42, n_jobs=-1)
    iso_model.fit(X_scaled)
    
    # Save Isolation Forest
    joblib.dump(iso_model, 'models/isolation_forest.joblib')
    system_logger.info("Isolation Forest model saved to models/isolation_forest.joblib")
    
    system_logger.info("Model training pipeline completed successfully.")

if __name__ == "__main__":
    os.makedirs('models', exist_ok=True)
    train_and_evaluate()
