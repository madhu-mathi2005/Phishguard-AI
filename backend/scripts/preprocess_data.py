import pandas as pd
import os

RAW_DATA_DIR = "data/raw"
PROCESSED_DATA_DIR = "data/processed"
PHISHTANK_RAW_PATH = os.path.join(RAW_DATA_DIR, "phishtank_raw.csv")
TRANCO_RAW_PATH = os.path.join(RAW_DATA_DIR, "tranco_raw.csv")
PROCESSED_DATA_PATH = os.path.join(PROCESSED_DATA_DIR, "url_dataset.csv")

SAMPLE_SIZE = 20000

def preprocess_and_combine():
    print("--- Starting Data Preprocessing ---")
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)

    try:
        print("Processing PhishTank data...")
        phish_df = pd.read_csv(PHISHTANK_RAW_PATH)
        phish_df = phish_df[['url']]
        phish_df['label'] = 1
        phish_df = phish_df.sample(n=min(SAMPLE_SIZE, len(phish_df)), random_state=42)
        print(f"Processed {len(phish_df)} phishing URLs.")
    except FileNotFoundError:
        print(f"Error: PhishTank raw data not found at {PHISHTANK_RAW_PATH}. Please run download_data.py first.")
        return

    try:
        print("Processing Tranco data...")
        tranco_df = pd.read_csv(TRANCO_RAW_PATH, header=None, names=['rank', 'domain'])
        tranco_df['url'] = 'http://' + tranco_df['domain']
        tranco_df = tranco_df[['url']]
        tranco_df['label'] = 0 
        tranco_df = tranco_df.head(SAMPLE_SIZE)
        print(f"Processed {len(tranco_df)} benign URLs.")
    except FileNotFoundError:
        print(f"Error: Tranco raw data not found at {TRANCO_RAW_PATH}. Please run download_data.py first.")
        return

    print("Combining datasets...")
    combined_df = pd.concat([phish_df, tranco_df], ignore_index=True)
    combined_df = combined_df.sample(frac=1, random_state=42).reset_index(drop=True)
    combined_df.to_csv(PROCESSED_DATA_PATH, index=False)
    print(f"Successfully created processed dataset with {len(combined_df)} URLs.")
    print(f"Dataset saved to: {PROCESSED_DATA_PATH}")

if __name__ == "__main__":
    preprocess_and_combine()
