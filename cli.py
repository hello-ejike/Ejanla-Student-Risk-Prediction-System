# cli.py
# Final version with the enhanced recommender and robust input handling.

import os
import re # Import the regular expression module
import database
from dotenv import load_dotenv
from feature_engineering import FeatureEngineer
from predictor import RiskPredictor
from recommender import Recommender
import pandas as pd

def predict_for_student(student_id):
    """
    Fetches data, predicts risk, and generates a full intervention report.
    """
    load_dotenv()
    
    DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT = (
        os.getenv("DB_HOST"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"),
        os.getenv("DB_NAME"), os.getenv("DB_PORT")
    )
    connection = database.create_db_connection(DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT)
    if connection is None: return

    student_data_raw = database.get_student_data(connection, student_id)
    connection.close()
    
    if student_data_raw['academics'].empty:
        print(f"❌ No academic records found for student_id: {student_id}")
        return

    feature_engineer = FeatureEngineer(student_data_raw)
    student_data_processed = feature_engineer.run()

    latest_term_records = student_data_processed.sort_values(by=['exam_year', 'term'], ascending=[False, False])
    if latest_term_records.empty:
        print("❌ Could not determine the latest records for prediction.")
        return
    
    latest_year = latest_term_records.iloc[0]['exam_year']
    latest_term = latest_term_records.iloc[0]['term']
    records_to_predict = latest_term_records[
        (latest_term_records['exam_year'] == latest_year) & 
        (latest_term_records['term'] == latest_term)
    ]

    predictor = RiskPredictor()
    recommender = Recommender()

    if predictor.model:
        predictions, confidences = predictor.predict(records_to_predict)
        
        # --- Display Rich Report ---
        print("\n" + "="*80)
        student_name = f"{records_to_predict.iloc[0]['first_name']} {records_to_predict.iloc[0]['last_name']}"
        records_to_predict['student_name'] = student_name 
        class_info = records_to_predict.iloc[0]['current_class']
        term_info = f"{latest_term} Term, {latest_year}"
        
        print(f"INTERVENTION REPORT FOR: {student_name.upper()} ({student_id})")
        print(f"CLASS: {class_info} | TERM: {term_info}")
        print("="*80)

        recommendations = recommender.generate_batch_recommendations(
            records_to_predict, predictions, confidences
        )
        
        report_text = recommender.export_recommendations(recommendations, filename=None)
        print(report_text)


def main():
    """Main function to run the CLI."""
    while True:
        student_id_input = input("Enter Student ID to predict risk (or 'exit' to quit): ").strip()
        
        if student_id_input.lower() == 'exit':
            break
        
        # --- FIX: Sanitize the input to only keep digits ---
        sanitized_input = re.sub(r'\D', '', student_id_input)
        
        if not sanitized_input:
            print(f"Invalid input: '{student_id_input}'. Please enter a numeric student ID.")
            continue

        try:
            student_id = int(sanitized_input)
            predict_for_student(student_id)
        except Exception as e:
            # A general exception handler is better as the ValueError is now handled
            print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
