import shap
import joblib
import numpy as np
import os
from ..core.config import GOOGLE_API_KEY
import google.generativeai as genai

MODELS_DIR = "models"
MODEL_PATH = os.path.join(MODELS_DIR, "phishguard_model.joblib")

try:
    MODEL = joblib.load(MODEL_PATH)
    EXPLAINER = shap.TreeExplainer(MODEL)
    print("SHAP explainer initialized successfully.")
except (FileNotFoundError, Exception) as e:
    MODEL = None
    EXPLAINER = None
    print(f"Warning: SHAP explainer could not be initialized. Error: {e}")

genai.configure(api_key=GOOGLE_API_KEY)
GENERATION_CONFIG = {"temperature": 0.3, "top_p": 1.0, "top_k": 32}
SAFETY_SETTINGS = [{"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"}, {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"}, {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"}, {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}]
GEMINI_MODEL = genai.GenerativeModel('gemini-2.5-flash', generation_config=GENERATION_CONFIG, safety_settings=SAFETY_SETTINGS)


def generate_natural_language_explanation(url: str, final_verdict: str, shap_values_summary: str) -> str:
    if not GOOGLE_API_KEY:
        return "Explanation generation failed: Google API key not configured."

    prompt = f"""
    You are an AI cybersecurity analyst. Your task is to explain why a URL was classified as "{final_verdict}".
    Use the provided evidence from a SHAP analysis to create a clear, concise, and non-technical explanation.

    URL Analyzed: {url}
    Final Verdict: {final_verdict}

    SHAP Analysis (Top features influencing the decision):
    {shap_values_summary}

    Based on this evidence, write a one-paragraph explanation for a non-technical user.
    Start with a direct statement about the URL. Focus only on the most important factors.
    Do not mention SHAP, machine learning, or features by their technical names. Instead of 'url_length', say 'the length of the URL'. Instead of 'special_chars', say 'the number of special symbols'.
    
    Example:
    "This URL is considered high-risk because it uses an unusual number of special symbols and is significantly longer than a typical website address, both common tactics used by attackers to hide the true destination."
    """
    
    try:
        response = GEMINI_MODEL.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Explanation generation failed due to an API error: {e}"

def get_shap_summary(feature_vector, feature_names):
    if not EXPLAINER:
        return "SHAP explainer is not available."

    try:
        shap_values = EXPLAINER.shap_values(feature_vector)
        shap_values_for_phishing = shap_values[1][0]
        feature_shap_map = dict(zip(feature_names, shap_values_for_phishing))
        sorted_features = sorted(feature_shap_map.items(), key=lambda item: abs(item[1]), reverse=True)
        summary = "Top factors influencing the score:\n"
        for feature, value in sorted_features[:5]:
            if "char" in feature:
                feature_text = f"the character sequence '{feature.split('=')[-1]}'"
            else:
                feature_text = feature.replace("_", " ")

            if value > 0:
                summary += f"- The presence of {feature_text} significantly INCREASED the risk score.\n"
            else:
                summary += f"- The nature of {feature_text} significantly DECREASED the risk score.\n"
        
        return summary
    except Exception as e:
        return f"An error occurred during SHAP value calculation: {e}"

