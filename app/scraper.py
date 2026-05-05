import json
import re
from dataclasses import dataclass
from typing import Any

import requests
from bs4 import BeautifulSoup

from app.config import get_settings


class ScrapingError(RuntimeError):
    pass


@dataclass
class ScrapedRecipePage:
    url: str
    title: str
    text: str
    json_ld: list[dict[str, Any]]


def scrape_recipe_page(url: str) -> ScrapedRecipePage:
    settings = get_settings()
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=settings.request_timeout_seconds)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise ScrapingError(f"Unable to fetch recipe URL: {exc}") from exc

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "form", "nav", "footer"]):
        tag.decompose()

    title = ""
    if soup.find("h1"):
        title = soup.find("h1").get_text(" ", strip=True)
    elif soup.title:
        title = soup.title.get_text(" ", strip=True)

    text = soup.get_text("\n", strip=True)
    text = re.sub(r"\n{3,}", "\n\n", text)

    json_ld = _extract_json_ld(response.text)
    if len(text) < 100:
        raise ScrapingError("The page did not contain enough readable recipe content.")

    return ScrapedRecipePage(url=url, title=title or "Untitled Recipe", text=text[:20000], json_ld=json_ld)


def _extract_json_ld(html: str) -> list[dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    blocks: list[dict[str, Any]] = []
    for script in soup.find_all("script", type="application/ld+json"):
        raw = script.string or script.get_text()
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(data, list):
            blocks.extend(item for item in data if isinstance(item, dict))
        elif isinstance(data, dict):
            graph = data.get("@graph")
            if isinstance(graph, list):
                blocks.extend(item for item in graph if isinstance(item, dict))
            blocks.append(data)
    return blocks


def find_schema_recipe(json_ld: list[dict[str, Any]]) -> dict[str, Any] | None:
    for block in json_ld:
        block_type = block.get("@type")
        if block_type == "Recipe" or (isinstance(block_type, list) and "Recipe" in block_type):
            return block
    return None

