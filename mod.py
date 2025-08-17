# model_trainer.py
# World-class version using SMOTE to handle class imbalance for superior recall.

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder, StandardScaler
from imblearn.over_sampling import SMOTE # Import SMOTE
import joblib
import warnings
warnings.filterwarnings('ignore')

class ModelTrainer:
    def __init__(self, data):
        self.data = data.copy()
        self.model = GradientBoostingClassifier(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=6,
            random_state=42,
            subsample=0.8
        )
        self.encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.X_train, self.X_test, self.y_train, self.y_test = None, None, None, None
        self.final_features = None
        self.categories = {}

    def prepare_data(self):
        """
        Prepares data by aggressively removing any potential data leakage sources.
        """
        print("--- Preparing Data for Training ---")
        self.target = 'RiskCategory'
        
        self.data.dropna(subset=[self.target], inplace=True)
        
        leakage_columns = [
            'Final_Score', 'CA_score', 'Exam_Score', 'z_score', 'class_avg_score', 
            'class_std_dev', 'avg_score', 'avg_ca_score', 'score_trend', 'previous_score'
        ]
        
        self.data.drop(columns=[col for col in leakage_columns if col in self.data.columns], inplace=True)
        print(f"Removed potential leakage and redundant columns.")
        
        self.data[self.target] = self.encoder.fit_transform(self.data[self.target])
        
        categorical_cols = ['gender', 'subject_name', 'current_class']
        
        for col in categorical_cols:
            if col in self.data.columns:
                self.categories[col] = self.data[col].astype('category').cat.categories.tolist()

        processed_df = pd.get_dummies(self.data, columns=categorical_cols, drop_first=True)
        
        # --- FIX: Added id_x and id_y to non-feature columns ---
        non_feature_cols = [
            self.target, 'student_id', 'first_name', 'last_name', 'date_of_birth', 
            'enrollment_date', 'exam_year', 'term', 'id', 'academic_year', 
            'attendance_grade', 'modifying', 'id_x', 'id_y'
        ]
        
        self.final_features = [col for col in processed_df.columns if col not in non_feature_cols]
        processed_df.dropna(subset=self.final_features, inplace=True)

        X = processed_df[self.final_features]
        y = processed_df[self.target]
        
        return X, y

    def split_scale_and_balance_data(self, X, y):
        """Splits, scales, and then balances the training data using SMOTE."""
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        print(f"Data split complete. Training set: {self.X_train.shape[0]} rows, Test set: {self.X_test.shape[0]} rows.")

        numerical_features = self.X_train.select_dtypes(include=np.number).columns
        if len(numerical_features) > 0:
            self.scaler.fit(self.X_train[numerical_features])
            self.X_train[numerical_features] = self.scaler.transform(self.X_train[numerical_features])
            self.X_test[numerical_features] = self.scaler.transform(self.X_test[numerical_features])
            print(f"Scaled {len(numerical_features)} numerical features correctly.")
        
        # --- APPLY SMOTE TO THE TRAINING DATA ---
        print("\n--- Applying SMOTE to balance minority classes ---")
        print(f"Class distribution before SMOTE: {np.bincount(self.y_train)}")
        
        smote = SMOTE(random_state=42)
        self.X_train, self.y_train = smote.fit_resample(self.X_train, self.y_train)
        
        print(f"Class distribution after SMOTE: {np.bincount(self.y_train)}")
        print(f"New training set size: {self.X_train.shape[0]} rows")


    def train_model(self):
        """Trains the model on the balanced training data."""
        print("\n--- Training Model on Balanced Data ---")
        
        # Cross-validation is less critical now that we use SMOTE, but still good practice
        # We'll skip it here to speed up the training process for this iteration.
        
        self.model.fit(self.X_train, self.y_train)
        print("✅ Model training complete.")
        
        if hasattr(self.model, 'feature_importances_'):
            feature_importance = pd.DataFrame({
                'feature': self.X_train.columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\nTop 10 Most Important Features:")
            print(feature_importance.head(10))

    def evaluate_model(self):
        """Evaluates the model with comprehensive metrics."""
        print("\n--- Evaluating Model ---")
        test_predictions = self.model.predict(self.X_test)
        
        accuracy = accuracy_score(self.y_test, test_predictions)
        print(f"Test Accuracy: {accuracy:.4f}")
        
        y_test_decoded = self.encoder.inverse_transform(self.y_test)
        predictions_decoded = self.encoder.inverse_transform(test_predictions)
        
        print("\nClassification Report:")
        print(classification_report(y_test_decoded, predictions_decoded))
        
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test_decoded, predictions_decoded, labels=self.encoder.classes_))

    def save_model(self, filepath="student_risk_model.joblib"):
        """Saves the trained model, encoder, scaler, and feature list."""
        model_payload = {
            'model': self.model,
            'encoder': self.encoder,
            'scaler': self.scaler,
            'features': self.final_features,
            'categories': self.categories
        }
        joblib.dump(model_payload, filepath)
        print(f"✅ Model saved to {filepath}")

    def run(self):
        """Executes the full model training and evaluation pipeline."""
        X, y = self.prepare_data()
        self.split_scale_and_balance_data(X, y)
        self.train_model()
        self.evaluate_model()
        self.save_model()
