"""
NOVA Web Search Module
Opens web searches and websites.
"""

import webbrowser
import urllib.parse


class WebSearch:
    """Handles web searching and website opening."""

    def search(self, query: str) -> dict:
        """Open a Google search for the given query."""
        if not query:
            return {"status": "error", "error": "No search query provided."}

        try:
            encoded = urllib.parse.quote(query)
            url = f"https://www.google.com/search?q={encoded}"
            webbrowser.open(url)

            return {
                "status": "success",
                "data": {"query": query, "engine": "Google", "url": url},
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def open_website(self, url: str) -> dict:
        """Open a specific website URL."""
        if not url:
            return {"status": "error", "error": "No URL provided."}

        # Add https:// if not present
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        try:
            webbrowser.open(url)
            return {
                "status": "success",
                "data": {"url": url, "action": "opened"},
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
