from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterator
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
    from bs4.element import Tag
except ImportError as exc:
    raise SystemExit(
        "Missing runtime dependency. Install requests and beautifulsoup4 before using this skill."
    ) from exc


ROOT_URL = "https://krpc.github.io/krpc/python.html"
ALLOWED_PREFIX = "https://krpc.github.io/krpc/python"
REQUEST_TIMEOUT = 15
MAX_PAGES = 300
MAX_PAGE_CHARS = 20000
MAX_MEMBER_DESCRIPTION_CHARS = 1200


@dataclass(frozen=True)
class DocPage:
    url: str
    slug: str
    title: str
    text: str


@dataclass(frozen=True)
class CrawledPage:
    page: DocPage
    soup: BeautifulSoup


@dataclass(frozen=True)
class MemberEntry:
    member_id: str
    title: str
    url: str
    signature: str
    description: str


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    return parsed._replace(query="", fragment="").geturl()


def normalize_slug_or_url(value: str) -> str:
    stripped = value.strip()
    if stripped.startswith("http://") or stripped.startswith("https://"):
        path = urlparse(normalize_url(stripped)).path
        return path.split("/krpc/")[-1]
    return stripped.lstrip("/")


def page_to_slug(url: str) -> str:
    return urlparse(url).path.split("/krpc/")[-1]


def slug_to_url(slug_or_url: str) -> str:
    stripped = slug_or_url.strip()
    if stripped.startswith("http://") or stripped.startswith("https://"):
        return normalize_url(stripped)

    normalized_slug = normalize_slug_or_url(stripped)
    if not normalized_slug.startswith("python/"):
        normalized_slug = f"python/{normalized_slug}"
    return f"https://krpc.github.io/krpc/{normalized_slug}"


def allowed(url: str) -> bool:
    normalized = normalize_url(url)
    return normalized.startswith(ALLOWED_PREFIX) and normalized.endswith(".html")


def extract_text(soup: BeautifulSoup) -> str:
    main = soup.find("div", class_="document")
    container = main if isinstance(main, Tag) else soup
    text = container.get_text("\n", strip=True)
    lines = [line for line in (segment.strip() for segment in text.splitlines()) if line]
    return "\n".join(lines)[:MAX_PAGE_CHARS]


def extract_page_title(soup: BeautifulSoup, fallback: str) -> str:
    title_tag = soup.title
    if title_tag is None:
        return fallback
    title = title_tag.get_text(strip=True)
    return title if title else fallback


def fetch_soup(session: requests.Session, url: str) -> BeautifulSoup:
    response = session.get(normalize_url(url), timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def _get_string_attr(tag: Tag, name: str) -> str:
    value = tag.attrs.get(name)
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        for item in value:
            if isinstance(item, str):
                return item
    return ""


def iter_links(base_url: str, soup: BeautifulSoup) -> Iterator[str]:
    for element in soup.select("a[href]"):
        if not isinstance(element, Tag):
            continue
        href = _get_string_attr(element, "href").strip()
        if not href:
            continue
        linked = normalize_url(urljoin(base_url, href))
        if allowed(linked):
            yield linked


def extract_members(page_url: str, title: str, soup: BeautifulSoup) -> list[MemberEntry]:
    members: list[MemberEntry] = []
    for element in soup.select("dt[id]"):
        if not isinstance(element, Tag):
            continue
        member_id = _get_string_attr(element, "id").strip()
        if not member_id:
            continue
        description_tag = element.find_next_sibling("dd")
        description = ""
        if isinstance(description_tag, Tag):
            description = " ".join(description_tag.get_text(" ", strip=True).split())
            description = description[:MAX_MEMBER_DESCRIPTION_CHARS]
        signature = " ".join(element.get_text(" ", strip=True).split())
        members.append(
            MemberEntry(
                member_id=member_id,
                title=title,
                url=f"{page_url}#{member_id}",
                signature=signature,
                description=description,
            )
        )
    return members


def crawl_live_docs(
    session: requests.Session,
    *,
    root_url: str = ROOT_URL,
    max_pages: int = MAX_PAGES,
) -> Iterator[CrawledPage]:
    queue: deque[str] = deque([normalize_url(root_url)])
    seen: set[str] = set()

    while queue and len(seen) < max_pages:
        url = normalize_url(queue.popleft())
        if url in seen:
            continue
        seen.add(url)

        try:
            soup = fetch_soup(session, url)
        except requests.RequestException:
            continue

        slug = page_to_slug(url)
        title = extract_page_title(soup, slug)
        text = extract_text(soup)
        page = DocPage(url=url, slug=slug, title=title, text=text)
        yield CrawledPage(page=page, soup=soup)

        for linked in iter_links(url, soup):
            if linked not in seen and linked not in queue:
                queue.append(linked)


def build_snippet(text: str, query: str, *, width: int = 240) -> str:
    normalized_text = " ".join(text.split())
    if not normalized_text:
        return ""

    lowered_text = normalized_text.lower()
    lowered_query = query.lower()
    index = lowered_text.find(lowered_query)
    if index < 0:
        return normalized_text[:width]

    start = max(0, index - 80)
    end = min(len(normalized_text), index + 160)
    return normalized_text[start:end]
