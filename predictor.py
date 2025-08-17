# predictor.py
# Definitive version with robust category handling to prevent prediction errors.

import pandas as pd
import joblib
import numpy as np

class RiskPredictor:
    def __init__(self, model_path="student_risk_model.joblib"):
        try:
            payload = joblib.load(model_path)
            self.model = payload['model']
            self.encoder = payload['encoder']
            self.scaler = payload['scaler']
            self.features = payload['features']
            self.categories = payload['categories'] # Load the saved categories
            print(f"✅ Model loaded successfully from {model_path}")
        except FileNotFoundError:
            print(f"❌ Error: Model file not found at {model_path}. Please train the model first.")
            self.model = None

    def prepare_data(self, new_data_df):
        """
        Prepares new data for prediction using stored categories to ensure consistency.
        """
        # --- FIX: Enforce consistent categorical encoding using stored categories ---
        for col, cats in self.categories.items():
            if col in new_data_df.columns:
                # Set the column to the Categorical dtype with all possible categories
                new_data_df[col] = pd.Categorical(new_data_df[col], categories=cats)

        # One-hot encode the new data. It will now create a column for every possible category.
        processed_df = pd.get_dummies(new_data_df, columns=self.categories.keys(), drop_first=True)
        
        # Use reindex as a final safety net to ensure perfect alignment
        aligned_df = processed_df.reindex(columns=self.features, fill_value=0)
        
        # Scale the numerical features
        numerical_features = aligned_df.select_dtypes(include=np.number).columns
        if len(numerical_features) > 0:
            aligned_df[numerical_features] = self.scaler.transform(aligned_df[numerical_features])
            
        return aligned_df

    def predict(self, student_data):
        """
        Makes a risk prediction and returns the category and confidence score.
        """
        if self.model is None:
            return ["Model not loaded."], [0.0]

        prepared_df = self.prepare_data(student_data)
        
        probabilities = self.model.predict_proba(prepared_df)
        confidences = probabilities.max(axis=1)
        encoded_prediction = np.argmax(probabilities, axis=1)
        decoded_prediction = self.encoder.inverse_transform(encoded_prediction)
        
        return decoded_prediction.tolist(), confidences.tolist()
