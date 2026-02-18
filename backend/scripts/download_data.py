import requests
import pandas as pd
import zipfile
import io
import os

PHISHTANK_URL = "http://data.phishtank.com/data/online-valid.csv"
TRANCO_URL = "https://tranco-list.eu/top-1m.csv.zip"

RAW_DATA_DIR = "data/raw"
PHISHTANK_RAW_PATH = os.path.join(RAW_DATA_DIR, "phishtank_raw.csv")
TRANCO_RAW_PATH = os.path.join(RAW_DATA_DIR, "tranco_raw.csv")

def download_and_extract_data():
    print("--- Starting Data Download ---")
    os.makedirs(RAW_DATA_DIR, exist_ok=True)

    try:
        print(f"Downloading PhishTank data from {PHISHTANK_URL}...")
        response = requests.get(PHISHTANK_URL)
        response.raise_for_status()
        with open(PHISHTANK_RAW_PATH, 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"Successfully saved PhishTank data to {PHISHTANK_RAW_PATH}")
    except requests.RequestException as e:
        print(f"Error downloading PhishTank data: {e}")

    try:
        print(f"Downloading Tranco Top 1M list from {TRANCO_URL}...")
        response = requests.get(TRANCO_URL)
        response.raise_for_status()
        
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            with z.open('top-1m.csv') as zf:
                with open(TRANCO_RAW_PATH, 'wb') as f:
                    f.write(zf.read())
        print(f"Successfully downloaded and extracted Tranco data to {TRANCO_RAW_PATH}")
    except requests.RequestException as e:
        print(f"Error downloading Tranco data: {e}")
    except zipfile.BadZipFile:
        print("Error: Downloaded file from Tranco is not a valid zip file.")

if __name__ == "__main__":
    download_and_extract_data()
