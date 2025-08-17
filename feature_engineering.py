# feature_engineering.py
# This script handles all data preprocessing and feature creation.

import pandas as pd
from datetime import datetime
import numpy as np

class FeatureEngineer:
    def __init__(self, data_dict):
        self.demographics_df = data_dict["demographics"].copy()
        self.academics_df = data_dict["academics"].copy()
        self.attendance_df = data_dict["attendance"].copy()

    def preprocess_and_merge(self):
        demographics_subset = self.demographics_df[['student_id', 'date_of_birth', 'gender', 'first_name', 'last_name']]
        merged_df = pd.merge(self.academics_df, demographics_subset, on='student_id', how='left')
        merged_df = pd.merge(merged_df, self.attendance_df.drop(columns=['current_class'], errors='ignore'),
                             on=['student_id', 'term'], how='left')
        return merged_df

    def create_base_features(self, df):
        """Creates features needed for both the model and the recommender."""
        df['CA_score'] = pd.to_numeric(df['CA_score'], errors='coerce')
        df['Exam_Score'] = pd.to_numeric(df['Exam_Score'], errors='coerce')
        df['date_of_birth'] = pd.to_datetime(df['date_of_birth'], errors='coerce')
        
        df['Final_Score'] = (df['CA_score'] * 0.4) + (df['Exam_Score'] * 0.6)
        current_year = datetime.now().year
        df['Age'] = current_year - df['date_of_birth'].dt.year

        def assign_risk_category(score):
            if score < 40: return 'Failing'
            elif 40 <= score < 50: return 'At-Risk'
            else: return 'Safe'
        df['RiskCategory'] = df['Final_Score'].apply(assign_risk_category)
        return df
    
    def create_recommendation_features(self, df):
        """Creates features needed ONLY for the recommender, not for model training."""
        print("Creating features for the recommendation engine...")
        # These features are created here to be available for the recommender,
        # but they are removed in model_trainer.py before training to prevent leakage.
        group_cols = ['current_class', 'subject_name', 'term', 'exam_year']
        class_stats = df.groupby(group_cols)['Final_Score'].agg(['mean', 'std']).reset_index()
        class_stats.rename(columns={'mean': 'class_avg_score', 'std': 'class_std_dev'}, inplace=True)
        
        df = pd.merge(df, class_stats, on=group_cols, how='left')
        df['z_score'] = (df['Final_Score'] - df['class_avg_score']) / df['class_std_dev']
        df.replace([np.inf, -np.inf], np.nan, inplace=True)
        df['z_score'] = df['z_score'].fillna(0)
        
        df['cramming_index'] = (df['Exam_Score'] - df['CA_score']) / (df['Exam_Score'] + df['CA_score'] + 1e-6)
        df['cramming_index'] = df['cramming_index'].fillna(0)
        
        # Aliasing for recommender compatibility
        df['avg_score'] = df['Final_Score']
        df['avg_ca_score'] = df['CA_score']
        
        return df

    def run(self):
        """Executes the full feature engineering pipeline."""
        print("--- Starting Feature Engineering ---")
        merged_data = self.preprocess_and_merge()
        featured_data = self.create_base_features(merged_data)
        # Create the recommendation features at the end
        final_data = self.create_recommendation_features(featured_data)
        
        print("✅ Advanced Feature Engineering complete.")
        return final_data
