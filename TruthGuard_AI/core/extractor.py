from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

def extract_article(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Enter a valid http/https URL.")
    response = requests.get(url, timeout=18, headers={"User-Agent":"Mozilla/5.0 TruthGuardAI/1.0"})
    response.raise_for_status()
    if len(response.content) > 5_000_000:
        raise ValueError("Page is too large to process.")
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script","style","nav","footer","header","aside","noscript"]):
        tag.decompose()
    article = soup.find("article")
    root = article if article else soup
    paragraphs = [p.get_text(" ", strip=True) for p in root.find_all(["h1","h2","p"])]
    text = "\n".join(p for p in paragraphs if len(p) > 35)
    if len(text) < 80:
        raise ValueError("Could not extract enough article text. Paste the article manually.")
    return text[:20000]
