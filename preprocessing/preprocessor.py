import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib
import os

class DataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
        # Define the exact features we expect for the model
        self.features = [
            'Flow Duration', 'Total Fwd Packets', 'Total Backward Packets',
            'Fwd Packet Length Max', 'Bwd Packet Length Max', 'Flow Bytes/s',
            'Flow Packets/s', 'Fwd IAT Total', 'Bwd IAT Total'
        ]
        
    def fit(self, df):
        """Fit the scaler and encoder on training data"""
        # Handle missing or infinite values
        df = df.replace([np.inf, -np.inf], np.nan).dropna()
        
        X = df[self.features]
        self.scaler.fit(X)
        
        if 'Label' in df.columns:
            # Fit label encoder
            self.label_encoder.fit(df['Label'])
            
    def transform(self, df):
        """Transform data using fitted scaler"""
        df_clean = df.replace([np.inf, -np.inf], np.nan).fillna(0)
        
        # Ensure all expected features exist
        for col in self.features:
            if col not in df_clean.columns:
                df_clean[col] = 0
                
        X = df_clean[self.features]
        X_scaled = self.scaler.transform(X)
        
        # Convert back to dataframe for easier handling later
        return pd.DataFrame(X_scaled, columns=self.features)
        
    def fit_transform(self, df):
        self.fit(df)
        return self.transform(df)
        
    def save(self, path='models/preprocessor.joblib'):
        """Save the preprocessor object"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self, path)
        print(f"Preprocessor saved to {path}")
        
    @classmethod
    def load(cls, path='models/preprocessor.joblib'):
        """Load a saved preprocessor"""
        return joblib.load(path)
