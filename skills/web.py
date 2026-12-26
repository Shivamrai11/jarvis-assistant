"""Web searches in the default browser."""
import webbrowser
from urllib.parse import quote_plus

from skills import tool

SITES = {
    "google": "https://www.google.com/search?q=",
    "youtube": "https://www.youtube.com/results?search_query=",
}


@tool(
    "Open search results in the browser. This does not return the results to you.",
    {"query": {"type": "string"}, "site": {"type": "string", "enum": list(SITES)}},
    ["query", "site"],
)
def search_web(query, site):
    if not webbrowser.open(SITES[site] + quote_plus(query)):
        raise RuntimeError("Could not open a browser")
    return f"Opened {site} results for '{query}'."
