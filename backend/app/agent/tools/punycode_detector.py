from langchain.tools import tool
from urllib.parse import urlparse

@tool
def punycode_detector(url: str) -> str:
    """
    Detects the presence of Punycode in a URL's domain name.
    Punycode can be used in homograph attacks to impersonate legitimate domains (e.g., 'xn--oogle-wmc.com' for 'gоogle.com').
    """

    try:
        domain = urlparse(url).netloc.lower()
        if domain.startswith('xn--') or '.xn--' in domain:
            return f"Punycode detected in domain '{domain}'. This could be a homograph attack."
        else:
            return "No Punycode detected in the domain."
    except Exception as e:
        return f"An error occurred during Punycode detection for {url}. Error: {str(e)}"
