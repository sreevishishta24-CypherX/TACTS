"""
scraper.py — Gathers real-world context for a debate topic
Uses Wikipedia and DuckDuckGo for factual grounding.
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import re


def scrape_wikipedia(topic: str) -> str:
    """Fetch intro paragraph from Wikipedia for the given topic."""
    try:
        search_url = "https://en.wikipedia.org/w/api.php"
        headers = {"User-Agent": "DebateSystem/1.0 (test@example.com)"}
        params = {
            "action": "query",
            "list": "search",
            "srsearch": topic,
            "format": "json",
            "srlimit": 1,
        }
        resp = requests.get(search_url, params=params, headers=headers, timeout=8)
        data = resp.json()
        results = data.get("query", {}).get("search", [])
        if not results:
            return ""

        page_title = results[0]["title"]
        page_url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(page_title)}"
        page_resp = requests.get(page_url, headers=headers, timeout=8)
        soup = BeautifulSoup(page_resp.text, "html.parser")

        # Get first 3 non-empty paragraphs from article body
        content_div = soup.find("div", {"id": "mw-content-text"})
        if not content_div:
            return ""

        paragraphs = content_div.find_all("p")
        collected = []
        for p in paragraphs:
            text = p.get_text(strip=True)
            # Remove citation markers like [1], [2]
            text = re.sub(r"\[\d+\]", "", text)
            if len(text) > 80:
                collected.append(text)
            if len(collected) >= 3:
                break

        return "\n\n".join(collected)

    except Exception as e:
        print(f"[Scraper] Wikipedia error: {e}")
        return ""


def scrape_duckduckgo_snippets(topic: str) -> list[str]:
    """Scrape DuckDuckGo instant answers for quick facts."""
    try:
        url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(topic)}&format=json&no_redirect=1"
        resp = requests.get(url, timeout=8)
        data = resp.json()

        snippets = []
        abstract = data.get("AbstractText", "").strip()
        if abstract:
            snippets.append(abstract)

        for item in data.get("RelatedTopics", [])[:4]:
            text = item.get("Text", "").strip()
            if text and len(text) > 40:
                snippets.append(text)

        return snippets

    except Exception as e:
        print(f"[Scraper] DuckDuckGo error: {e}")
        return []


def gather_topic_context(topic: str) -> str:
    """
    Master function: collects factual context from multiple sources.
    Returns a formatted string to inject into model prompts.
    """
    print(f"[Scraper] Gathering context for: '{topic}'")
    sections = []

    wiki_text = scrape_wikipedia(topic)
    if wiki_text:
        sections.append(f"=== Wikipedia Overview ===\n{wiki_text}")

    ddg_snippets = scrape_duckduckgo_snippets(topic)
    if ddg_snippets:
        joined = "\n- ".join(ddg_snippets)
        sections.append(f"=== Related Facts ===\n- {joined}")

    if not sections:
        return f"No background information was found online for '{topic}'. Use your training knowledge."

    context = "\n\n".join(sections)
    print(f"[Scraper] Context gathered ({len(context)} chars)")
    return context
