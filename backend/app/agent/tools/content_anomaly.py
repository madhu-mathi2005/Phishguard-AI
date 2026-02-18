from langchain.tools import tool
import requests
from bs4 import BeautifulSoup

SUSPICIOUS_KEYWORDS = [
    'verify your account', 'update your payment', 'login', 'password', 'urgent',
    'suspended', 'locked', 'confidential', 'security alert', 'confirm your identity'
]

@tool
def content_anomaly(url: str) -> str:
    """
    Scans the visible text content of a webpage for high-risk keywords often used in phishing attacks.
    Examples include 'urgent', 'verify your account', 'password expired', 'login'.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        text = soup.get_text().lower()
        
        found_keywords = [keyword for keyword in SUSPICIOUS_KEYWORDS if keyword in text]
        
        if found_keywords:
            return f"Suspicious keywords found on the page: {', '.join(found_keywords)}."
        else:
            return "No high-risk keywords found in the page content."
            
    except requests.RequestException as e:
        return f"Could not retrieve content from {url} for anomaly check. Error: {str(e)}"
    except Exception as e:
        return f"An error occurred during content anomaly check for {url}. Error: {str(e)}"
