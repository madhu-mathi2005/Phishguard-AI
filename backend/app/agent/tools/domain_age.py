from langchain.tools import tool
import whois
from urllib.parse import urlparse
from datetime import datetime
from dateutil.parser import parse as parse_date

@tool
def domain_age(url: str) -> str:
    """
    Calculates the age of a domain based on its creation date from the WHOIS record.
    Very new domains are often considered higher risk.
    """
    try:
        domain = urlparse(url).netloc
        w = whois.whois(domain)

        creation_date = w.creation_date
        if not creation_date:
            return f"Could not determine domain age for {domain}: No creation date found in WHOIS record."

        if isinstance(creation_date, list):
            creation_date = creation_date[0]
        if not isinstance(creation_date, datetime):
            creation_date = parse_date(str(creation_date))

        now_utc = datetime.now(creation_date.tzinfo)
        age = (now_utc - creation_date).days
        return f"Domain age for {domain}: {age} days."
    except Exception as e:
        error_str = str(e)
        if "No match for" in error_str:
            for line in error_str.splitlines():
                if "No match for" in line:
                    return f"Could not determine domain age for {url}. Error: {line.strip()}"
        return f"Could not determine domain age for {url}. An unexpected error occurred during lookup."
