from langchain.tools import tool
import joblib
import pandas as pd
from scipy.sparse import hstack
import os
import re
from urllib.parse import urlparse

MODELS_DIR = "models"
MODEL_PATH = os.path.join(MODELS_DIR, "phishguard_model.joblib")
VECTORIZER_PATH = os.path.join(MODELS_DIR, "tfidf_vectorizer.joblib")

try:
    MODEL = joblib.load(MODEL_PATH)
    VECTORIZER = joblib.load(VECTORIZER_PATH)
    print("ML model and vectorizer loaded successfully for prediction.")
except FileNotFoundError:
    MODEL, VECTORIZER = None, None
    print("Warning: Model or vectorizer not found. The ml_classifier tool will not work.")

def get_domain(url):
    try: return urlparse(url).netloc
    except: return ""
def digit_ratio(url): return len(re.findall(r'\d', url)) / len(url) if len(url) > 0 else 0
def special_char_ratio(url): return len(re.findall(r'[@_!#$%^&*()<>?/\|}{~:]', url)) / len(url) if len(url) > 0 else 0
def path_level_count(url): return urlparse(url).path.count('/')

def create_features_for_single_url(url: str):
    df = pd.DataFrame([{'url': url}])
    df['domain'] = df['url'].apply(get_domain)
    df['url_length'] = df['url'].apply(len)
    df['domain_length'] = df['domain'].apply(len)
    df['has_ip'] = df['domain'].apply(lambda x: 1 if re.search(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', x) else 0)
    df['digit_ratio'] = df['url'].apply(digit_ratio)
    df['special_char_ratio'] = df['url'].apply(special_char_ratio)
    df['path_levels'] = df['url'].apply(path_level_count)

    lexical_features = df[['url_length', 'domain_length', 'has_ip', 'digit_ratio', 'special_char_ratio', 'path_levels']]
    tfidf_matrix = VECTORIZER.transform(df['domain'])
    
    combined_features = hstack([lexical_features.astype(float), tfidf_matrix])
    return combined_features, lexical_features.columns.tolist() + VECTORIZER.get_feature_names_out().tolist()

@tool
def ml_classifier(url: str) -> str:
    """
    Uses a pre-trained machine learning model to predict the probability of a URL being a phishing site.
    This tool performs feature extraction on the URL and returns a risk score.
    """

    if not MODEL or not VECTORIZER:
        return "ML classifier is not available because the model could not be loaded."
    try:
        feature_vector, feature_names = create_features_for_single_url(url)
        prediction_proba = MODEL.predict_proba(feature_vector)
        phishing_probability = prediction_proba[0][1]
        return f"ML model phishing probability: {phishing_probability:.4f}."
    except Exception as e:
        return f"An error occurred in the ML classifier tool: {str(e)}"
