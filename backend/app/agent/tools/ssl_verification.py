from langchain.tools import tool
import ssl
import socket
from urllib.parse import urlparse
from datetime import datetime

@tool
def ssl_verification(url: str) -> str:
    """
    Verifies the SSL/TLS certificate of a domain.
    It checks for a valid certificate and extracts the issuer and expiration date.
    A missing or invalid certificate is a major red flag.
    """

    try:
        domain = urlparse(url).netloc
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443)) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                
        issuer = dict(x[0] for x in cert['issuer'])
        expires = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
        
        return (f"SSL Certificate for {domain}:\n"
                f"Issuer: {issuer.get('organizationName', 'N/A')}\n"
                f"Expires: {expires.isoformat()}\n"
                f"Status: Valid")
    except (ssl.SSLError, socket.gaierror) as e:
        return f"SSL verification failed for {url}. The site may not use SSL or the certificate is invalid. Error: {str(e)}"
    except Exception as e:
        return f"An unexpected error occurred during SSL verification for {url}. Error: {str(e)}"
