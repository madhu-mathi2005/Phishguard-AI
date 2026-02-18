from langchain.tools import tool
from urllib.parse import urlparse

POPULAR_BRANDS = ['google', 'facebook', 'microsoft', 'apple', 'amazon', 'netflix', 'paypal', 'ebay']

@tool
def brand_mismatch(url: str) -> str:
    """
    Checks for brand impersonation in a URL. 
    It identifies if a well-known brand name (e.g., 'paypal', 'google') is present in the subdomain or path while the main domain is different, which is a common phishing tactic.
    """
    try:
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        
        for brand in POPULAR_BRANDS:
            if brand in domain and not domain.endswith(f'.{brand}.com'):
                return f"Potential brand mismatch found: The name '{brand}' is in the URL, but the root domain is not '{brand}.com'."
                
        return "No obvious brand mismatches found in the domain."
    except Exception as e:
        return f"An error occurred during brand mismatch check for {url}. Error: {str(e)}"
