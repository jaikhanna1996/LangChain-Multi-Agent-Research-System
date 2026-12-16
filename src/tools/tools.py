import os
import re
import requests
import trafilatura
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_core.tools import tool
from readability import Document
from tavily import TavilyClient

load_dotenv()
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise RuntimeError("TAVILY_API_KEY is missing. Add it to the .env file.")

tavily_tool = TavilyClient(api_key=TAVILY_API_KEY)


@tool
def web_search(query: str) -> str:
    """Search the web for a query and return the most relevant results."""
    results = tavily_tool.search(query=query, max_results=5)

    out = []
    for r in results["results"]:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )
    return "\n".join(out)





@tool
def scrape_url(url: str) -> str:
    """Scrape the content of a URL and return the text."""


    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3",
        "Accept-Language": "en-US,en;q=0.9",
        "Referrer": "https://www.google.com/",
    }

    try: 
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        html = response.text

        #Strategy 1 -  trafilatura (for article/blogs)

        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False,
        )

        if extracted and len(extracted.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', extracted)
            return cleaned[:5000]


        #Strategy 2 - readability (for general web pages)
        doc = Document(html)
        clean_html = doc.summary()
        soup = BeautifulSoup(clean_html, 'html.parser')

        for tag in soup([
            "script", "style", "header", "footer", "nav", "aside"
        ]): 
            tag.decompose()

        text = soup.get_text(separator=' ', strip=True)

        if text and len(text.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', text)
            return cleaned[:5000]


        #Strategy 3 - fallback to raw text extraction

        soup = BeautifulSoup(html, 'html.parser')

        for tag in soup([
            "script", "style", "header", "footer", "nav", "aside"
        ]): 
            tag.decompose()

        text = soup.get_text(separator=' ', strip=True)

        cleaned = re.sub(r'\s+', ' ', text)

        if len(cleaned) > 200:
            return cleaned[:5000]
        return (
            "No substantial text content found. The page may require JavaScript "
            "rendering or restrict automated requests."
        )

    except requests.exceptions.Timeout:
        return "Request timed out while trying to scrape the URL."
    except requests.exceptions.HTTPError as e:
        return f"HTTP error occurred while trying to scrape the URL: {e}"
    except Exception as e:
        return f"An error occurred while trying to scrape the URL: {e}"

