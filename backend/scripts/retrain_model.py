import pandas as pd
import os
import sys

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)
from scripts.train_model import train_and_evaluate_model

PROCESSED_DATA_PATH = "data/processed/url_dataset.csv"
FEEDBACK_FILE = "data/feedback/user_feedback.csv"

def incorporate_feedback_and_retrain():
    print("--- Starting Retraining Process ---")
    os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)
    if not os.path.exists(FEEDBACK_FILE):
        print("Feedback file not found. Nothing to retrain with. Exiting.")
        return
        
    try:
        original_df = pd.read_csv(PROCESSED_DATA_PATH)
        feedback_df = pd.read_csv(FEEDBACK_FILE)
    except FileNotFoundError as e:
        print(f"Error: Could not find dataset file. {e}")
        return

    if feedback_df.empty:
        print("Feedback file is empty. No new data to incorporate. Exiting.")
        return

    print(f"Found {len(feedback_df)} new feedback entries.")
    
    feedback_for_training = feedback_df[['url', 'true_label']].rename(columns={'true_label': 'label'})
    
    combined_df = pd.concat([original_df, feedback_for_training]).drop_duplicates(subset='url', keep='last')
    
    combined_df.to_csv(PROCESSED_DATA_PATH, index=False)
    print(f"Updated dataset with {len(combined_df)} total entries.")
    
    train_and_evaluate_model()
    
    print("--- Retraining Process Complete ---")

if __name__ == "__main__":
    incorporate_feedback_and_retrain()
