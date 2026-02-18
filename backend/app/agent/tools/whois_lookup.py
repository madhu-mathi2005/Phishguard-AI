from langchain.tools import tool
import whois
from urllib.parse import urlparse

@tool
def whois_lookup(url: str) -> str:
    """
    Performs a WHOIS lookup to get domain registration data. 
    Extracts creation date, expiration date, and registrar information.
    This helps identify newly registered or suspicious domains.
    """
    try:
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        w = whois.whois(domain)

        if not w.registrar:
            return f"WHOIS lookup failed for {domain}. The domain may not exist or has no registration data."

        creation_date = w.creation_date.isoformat() if hasattr(w.creation_date, 'isoformat') else str(w.creation_date)
        expiration_date = w.expiration_date.isoformat() if hasattr(w.expiration_date, 'isoformat') else str(w.expiration_date)

        return (f"Domain: {domain}\n"
                f"Registrar: {w.registrar}\n"
                f"Creation Date: {creation_date}\n"
                f"Expiration Date: {expiration_date}")
    except Exception as e:
        error_str = str(e)
        if "No match for" in error_str:
            for line in error_str.splitlines():
                if "No match for" in line:
                    return f"WHOIS lookup failed for {url}. Error: {line.strip()}"
        return f"WHOIS lookup failed for {url}. An unexpected error occurred."
