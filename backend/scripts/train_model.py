import pandas as pd
import tldextract
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
from scipy.sparse import hstack
import joblib
import os
import re
from urllib.parse import urlparse

PROCESSED_DATA_PATH = "data/processed/url_dataset.csv"
MODELS_DIR = "models"
MODEL_PATH = os.path.join(MODELS_DIR, "phishguard_model.joblib")
VECTORIZER_PATH = os.path.join(MODELS_DIR, "tfidf_vectorizer.joblib")

def get_domain(url):
    try:
        return urlparse(url).netloc
    except:
        return ""

def digit_ratio(url):
    return len(re.findall(r'\d', url)) / len(url) if len(url) > 0 else 0

def special_char_ratio(url):
    return len(re.findall(r'[@_!#$%^&*()<>?/\|}{~:]', url)) / len(url) if len(url) > 0 else 0

def path_level_count(url):
    return urlparse(url).path.count('/')

def create_features(df):
    """Applies all feature engineering functions to the dataframe."""
    print("Creating improved lexical features...")
    df['domain'] = df['url'].apply(get_domain)
    df['url_length'] = df['url'].apply(len)
    df['domain_length'] = df['domain'].apply(len)
    df['has_ip'] = df['domain'].apply(lambda x: 1 if re.search(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', x) else 0)
    df['digit_ratio'] = df['url'].apply(digit_ratio)
    df['special_char_ratio'] = df['url'].apply(special_char_ratio)
    df['path_levels'] = df['url'].apply(path_level_count)

    lexical_features = df[['url_length', 'domain_length', 'has_ip', 'digit_ratio', 'special_char_ratio', 'path_levels']]
    
    print("Creating text-based features with TF-IDF on domain and path...")
    vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 4), max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(df['domain'])
    
    combined_features = hstack([lexical_features.astype(float), tfidf_matrix])
    
    return combined_features, vectorizer

def train_and_evaluate_model():
    """
    Main function to orchestrate the model training and evaluation pipeline.
    """
    print("--- Starting Model Training with Improved Features---")
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    try:
        df = pd.read_csv(PROCESSED_DATA_PATH)
        df.dropna(subset=['url'], inplace=True) 
    except FileNotFoundError:
        print(f"Dataset not found at {PROCESSED_DATA_PATH}. Please run preprocess_data.py first.")
        return

    features, vectorizer = create_features(df)
    labels = df['label']

    print("Splitting data into training and testing sets (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.2, random_state=42, stratify=labels
    )

    print("Training RandomForestClassifier...")
    model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1, class_weight='balanced')
    model.fit(X_train, y_train)

    print("Evaluating model performance...")
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n--- Model Evaluation ---")
    print(f"Accuracy: {accuracy:.4f}")
    if accuracy >= 0.96:
        print("Target accuracy of 96% or higher has been achieved! ✅")
    else:
        print("Target accuracy of 96% was not met. ❌")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Benign', 'Phishing']))

    print("Saving new model and vectorizer...")
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"Model saved to: {MODEL_PATH}")
    print(f"Vectorizer saved to: {VECTORIZER_PATH}")
    print("--- Model Training Complete ---")

if __name__ == "__main__":
    train_and_evaluate_model()
