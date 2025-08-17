# main.py
# Main script to run the student risk prediction system.

import os
import re
import database
from dotenv import load_dotenv
from feature_engineering import FeatureEngineer
from mod import ModelTrainer
from predictor import RiskPredictor

def main():
    """
    Main function to orchestrate the full data-to-model pipeline.
    """
    print("--- Starting Ejanla Student Risk Prediction System ---")
    
    load_dotenv()

    # --- DATABASE CONNECTION ---
    DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT = (
        os.getenv("DB_HOST"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"),
        os.getenv("DB_NAME"), os.getenv("DB_PORT")
    )
    connection = database.create_db_connection(DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT)
    
    if connection is None:
        print("❌ Could not connect to the database.")
        return

    # --- DATA FETCHING ---
    all_data = database.get_all_data(connection)
    connection.close()
    print("\nMySQL connection is closed.")

    # --- FEATURE ENGINEERING & MODEL TRAINING ---
    if all(not df.empty for df in all_data.values()):
        feature_engineer = FeatureEngineer(all_data)
        processed_data = feature_engineer.run()
        
        if not processed_data.empty:
            model_trainer = ModelTrainer(processed_data)
            # This single call now handles everything
            model_trainer.run()

            # --- PREDICTION DEMONSTRATION ---
            print("\n--- Running Prediction on Sample Data ---")
            predictor = RiskPredictor()
            
            # Access test data directly from the trained model_trainer object
            X_test = model_trainer.X_test
            y_test = model_trainer.y_test
            
            sample_data = processed_data.loc[X_test.index].head(5)
            actual_risk_encoded = y_test[:5]
            actual_risk = predictor.encoder.inverse_transform(actual_risk_encoded)
            
            predictions, _ = predictor.predict(sample_data)
            
            result_df = sample_data[['student_id', 'subject_name', 'Final_Score']].copy()
            result_df['Actual Risk'] = actual_risk
            result_df['Predicted Risk'] = predictions
            print(result_df)
        else:
            print("\n⚠️ Warning: Processed data is empty. Skipping model training.")
    else:
        print("\n⚠️ Warning: One or more DataFrames are empty. Skipping feature engineering.")

if __name__ == "__main__":
    main()
