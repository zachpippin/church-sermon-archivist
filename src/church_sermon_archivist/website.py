from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


SERMON_HINTS = ("sermon", "message", "watch", "media", "teachings", "livestream")


@dataclass
class WebsiteDiscovery:
    pages_checked: list[str]
    sermon_like_pages: list[str]
    youtube_links: list[str]
    possible_terms: list[str]


def crawl_website(start_url: str, limit: int = 12, timeout: int = 12) -> WebsiteDiscovery:
    if not start_url:
        return WebsiteDiscovery([], [], [], [])
    parsed = urlparse(start_url)
    if not parsed.scheme:
        start_url = f"https://{start_url}"
        parsed = urlparse(start_url)
    root_netloc = parsed.netloc

    queue: deque[str] = deque([start_url])
    seen: set[str] = set()
    pages_checked: list[str] = []
    sermon_like: set[str] = set()
    youtube_links: set[str] = set()
    terms: set[str] = set()

    while queue and len(pages_checked) < limit:
        url = queue.popleft()
        if url in seen:
            continue
        seen.add(url)
        try:
            response = requests.get(url, timeout=timeout, headers={"User-Agent": "church-sermon-archivist/0.1"})
            response.raise_for_status()
        except requests.RequestException:
            continue
        content_type = response.headers.get("content-type", "")
        if "html" not in content_type:
            continue
        pages_checked.append(url)
        soup = BeautifulSoup(response.text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        page_text = soup.get_text(" ", strip=True).lower()
        if any(hint in url.lower() or hint in title.lower() or hint in page_text for hint in SERMON_HINTS):
            sermon_like.add(url)

        for link in soup.find_all("a", href=True):
            href = str(link["href"]).strip()
            absolute = urljoin(url, href)
            parsed_link = urlparse(absolute)
            if "youtube.com" in parsed_link.netloc or "youtu.be" in parsed_link.netloc:
                youtube_links.add(absolute)
            if parsed_link.netloc == root_netloc and absolute not in seen:
                if any(hint in absolute.lower() for hint in SERMON_HINTS):
                    queue.append(absolute)

        for heading in soup.find_all(["h1", "h2", "h3"]):
            text = heading.get_text(" ", strip=True)
            if text and len(text) <= 80:
                terms.add(text)

    return WebsiteDiscovery(
        pages_checked=pages_checked,
        sermon_like_pages=sorted(sermon_like),
        youtube_links=sorted(youtube_links),
        possible_terms=sorted(terms)[:50],
    )
