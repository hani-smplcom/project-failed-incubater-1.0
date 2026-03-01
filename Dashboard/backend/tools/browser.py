from ddgs import DDGS
from playwright.sync_api import sync_playwright
import logging

logger = logging.getLogger("jarvis")

def search_web(query: str, max_results: int = 5):
    """Searches the web using DuckDuckGo and returns a list of results."""
    logger.info(f"TOOL: Searching web for '{query}'")
    try:
        results = DDGS().text(query, max_results=max_results)
        return results
    except Exception as e:
        logger.error(f"Search failed: {e}")
        return f"Error searching web: {e}"

def read_page(url: str):
    """Reads the text content of a web page using Playwright."""
    logger.info(f"TOOL: Reading page {url}")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(url, wait_until="domcontentloaded")
            content = page.evaluate("document.body.innerText")
            browser.close()
            # Truncate content provided to LLM to avoid context limits if necessary, 
            # but for now return full (clean up newlines)
            clean_content = "\n".join([line.strip() for line in content.splitlines() if line.strip()])
            return clean_content[:5000] + "..." if len(clean_content) > 5000 else clean_content
    except Exception as e:
        logger.error(f"Read page failed: {e}")
        return f"Error reading page: {e}"
