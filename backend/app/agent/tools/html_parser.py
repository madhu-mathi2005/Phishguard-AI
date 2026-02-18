from langchain.tools import tool
import requests
from bs4 import BeautifulSoup

@tool
def html_parser(url: str) -> str:
    """
    Parses the HTML of a webpage to identify potentially risky elements.
    It counts the number of script tags, iframes, and password input fields.
    An unusual number of these can indicate a malicious site.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        num_scripts = len(soup.find_all('script'))
        num_iframes = len(soup.find_all('iframe'))
        num_password_fields = len(soup.find_all('input', {'type': 'password'}))
        
        return (f"HTML Analysis for {url}:\n"
                f"Number of <script> tags: {num_scripts}\n"
                f"Number of <iframe> tags: {num_iframes}\n"
                f"Number of password fields: {num_password_fields}")
    except requests.RequestException as e:
        return f"Could not retrieve HTML from {url}. Error: {str(e)}"
    except Exception as e:
        return f"An error occurred during HTML parsing for {url}. Error: {str(e)}"
