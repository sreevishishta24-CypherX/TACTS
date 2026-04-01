"""
scraper.py — Web scraping module for fetching context about debate topics.
Uses requests + BeautifulSoup to pull summaries from DuckDuckGo and Wikipedia.
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import logging

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_duckduckgo(query: str, max_results: int = 3) -> list[dict]:
    """Scrape DuckDuckGo HTML search results for a query."""
    results = []
    try:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded}"
        resp = requests.get(url, headers=HEADERS, timeout=8)
        soup = BeautifulSoup(resp.text, "html.parser")
        for result in soup.select(".result__body")[:max_results]:
            title_el = result.select_one(".result__title")
            snippet_el = result.select_one(".result__snippet")
            title = title_el.get_text(strip=True) if title_el else ""
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            if title and snippet:
                results.append({"title": title, "snippet": snippet})
    except Exception as e:
        logger.warning(f"DuckDuckGo scrape failed: {e}")
    return results


def scrape_wikipedia(topic: str) -> str:
    """Fetch the intro section of a Wikipedia article for a topic."""
    try:
        search_url = (
            "https://en.wikipedia.org/w/api.php?action=query"
            "&list=search&format=json&srlimit=1&srsearch="
            + urllib.parse.quote_plus(topic)
        )
        search_resp = requests.get(search_url, headers=HEADERS, timeout=8)
        search_data = search_resp.json()
        pages = search_data.get("query", {}).get("search", [])
        if not pages:
            return ""

        page_title = pages[0]["title"]
        extract_url = (
            "https://en.wikipedia.org/w/api.php?action=query"
            "&prop=extracts&exintro&explaintext&format=json&redirects=1&titles="
            + urllib.parse.quote_plus(page_title)
        )
        extract_resp = requests.get(extract_url, headers=HEADERS, timeout=8)
        extract_data = extract_resp.json()
        pages_data = extract_data.get("query", {}).get("pages", {})
        for page in pages_data.values():
            extract = page.get("extract", "")
            # Trim to ~800 chars
            extract = re.sub(r"\s+", " ", extract).strip()
            return extract[:800]
    except Exception as e:
        logger.warning(f"Wikipedia scrape failed: {e}")
    return ""


def gather_context(topic: str) -> str:
    """
    Gather factual context for a debate topic from multiple sources.
    Returns a formatted string to be injected into model prompts.
    """
    wiki_summary = scrape_wikipedia(topic)
    web_results = scrape_duckduckgo(topic + " facts arguments", max_results=3)

    parts = [f"=== Research Context for: '{topic}' ===\n"]

    if wiki_summary:
        parts.append(f"[Wikipedia Summary]\n{wiki_summary}\n")

    if web_results:
        parts.append("[Web Search Snippets]")
        for i, r in enumerate(web_results, 1):
            parts.append(f"{i}. {r['title']}: {r['snippet']}")

    if len(parts) == 1:
        parts.append("No external context found. Debate based on general knowledge.")

    return "\n".join(parts)
