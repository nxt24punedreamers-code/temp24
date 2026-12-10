"""Agent 3: searches the web for public information about the client's brand
and suggests pitch-deck tone/visual direction, with every suggestion tied to
a source URL.

DuckDuckGo's HTML search blocks this environment's IP with a bot challenge,
and no search-API key (Tavily/Serper/Bing) is provisioned in this workshop
account, so this uses two no-key, non-blocking public APIs instead: Wikipedia
search+extracts (primary - reliable, always has a canonical URL) and
DuckDuckGo's Instant Answer JSON API (secondary - abstracts/related topics).
A plain Strands @tool the agent calls, not a fabricated answer.
"""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from strands import Agent, tool

_WS_TAG_RE = re.compile(r"<[^>]+>")


def _fetch_json(url: str, retries: int = 3) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "pitch-starter-pack/1.0"})
    for attempt in range(retries):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=10).read())
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise

from model.load import load_model
from pipeline.schemas import BrandInsight

SYSTEM_PROMPT = """\
You are a brand researcher supporting a pitch team. Use the `web_search` \
tool to find public information about the client's brand (positioning, \
recent campaigns, visual identity, tone of voice). Every suggestion you make \
must be traceable to a specific search result - include its URL in `sources`. \
If search results are thin or irrelevant, say so rather than inventing \
brand details. The search backend is rate-limited: issue at most 2-3 \
distinct queries total (combine topics into fewer, broader queries) rather \
than one query per sub-topic.
"""


def _wikipedia_search(query: str, limit: int) -> list[dict]:
    search_url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "list": "search", "srsearch": query, "format": "json", "srlimit": limit}
    )
    data = _fetch_json(search_url)
    results = []
    for hit in data.get("query", {}).get("search", []):
        title = hit["title"]
        snippet = _WS_TAG_RE.sub("", hit.get("snippet", ""))
        results.append(
            {
                "title": title,
                "url": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                "snippet": snippet,
            }
        )
    return results


def _duckduckgo_instant_answer(query: str) -> list[dict]:
    url = "https://api.duckduckgo.com/?" + urllib.parse.urlencode(
        {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
    )
    data = _fetch_json(url)
    results = []
    if data.get("AbstractText"):
        results.append({"title": data.get("Heading", ""), "url": data.get("AbstractURL", ""), "snippet": data["AbstractText"]})
    for topic in data.get("RelatedTopics", [])[:4]:
        if isinstance(topic, dict) and topic.get("Text"):
            results.append({"title": topic.get("Text", "")[:60], "url": topic.get("FirstURL", ""), "snippet": topic.get("Text", "")})
    return results


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the public web (Wikipedia + DuckDuckGo Instant Answer) and
    return titles/snippets/URLs.

    Args:
        query: search query
        max_results: how many results to return (default 5)
    """
    try:
        results = _wikipedia_search(query, max_results)
        if len(results) < max_results:
            time.sleep(0.5)
            results += _duckduckgo_instant_answer(query)
    except Exception as e:
        return json.dumps({"error": str(e)})
    return json.dumps(results[:max_results], indent=2)


def research_brand(client_name: str, context: str = "") -> BrandInsight:
    agent = Agent(model=load_model(), system_prompt=SYSTEM_PROMPT, tools=[web_search])
    prompt = f"Research the brand '{client_name}' for a pitch deck." + (f" Context: {context}" if context else "")
    return agent(prompt, structured_output_model=BrandInsight).structured_output


if __name__ == "__main__":
    import sys

    name = sys.argv[1] if len(sys.argv) > 1 else "Anthropic"
    print(research_brand(name).model_dump_json(indent=2))
