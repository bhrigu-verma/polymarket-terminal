"""
RSS news ingestor for NewsAlpha.

Fetches and normalizes news articles from multiple RSS feeds covering
politics, finance, crypto, and general news — the categories most relevant
to Polymarket prediction markets.
"""
import asyncio
import hashlib
import re
from datetime import datetime, timedelta, timezone
from typing import Optional
from xml.etree import ElementTree

import httpx
from loguru import logger


# ── RSS Feed Sources ────────────────────────────────────────────────
# Curated feeds that most frequently correlate with Polymarket market movements.
RSS_FEEDS: list[dict] = [
    # ── Politics & Government ────────────────────────────────────
    {"url": "https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml", "source": "nytimes", "category": "politics"},
    {"url": "https://feeds.washingtonpost.com/rss/politics", "source": "washingtonpost", "category": "politics"},
    {"url": "https://www.politico.com/rss/politicopicks.xml", "source": "politico", "category": "politics"},
    {"url": "https://feeds.bbci.co.uk/news/politics/rss.xml", "source": "bbc", "category": "politics"},
    {"url": "https://feeds.reuters.com/Reuters/PoliticsNews", "source": "reuters", "category": "politics"},

    # ── Finance & Economics ──────────────────────────────────────
    {"url": "https://feeds.reuters.com/reuters/businessNews", "source": "reuters", "category": "economics"},
    {"url": "https://feeds.bloomberg.com/markets/news.rss", "source": "bloomberg", "category": "economics"},
    {"url": "https://feeds.marketwatch.com/marketwatch/topstories/", "source": "marketwatch", "category": "economics"},
    {"url": "https://www.cnbc.com/id/100003114/device/rss/rss.html", "source": "cnbc", "category": "economics"},

    # ── Crypto ───────────────────────────────────────────────────
    {"url": "https://www.coindesk.com/arc/outboundfeeds/rss/", "source": "coindesk", "category": "crypto"},
    {"url": "https://cointelegraph.com/rss", "source": "cointelegraph", "category": "crypto"},
    {"url": "https://cryptonews.com/news/feed/", "source": "cryptonews", "category": "crypto"},
    {"url": "https://thedefiant.io/feed", "source": "thedefiant", "category": "crypto"},

    # ── Technology & AI ──────────────────────────────────────────
    {"url": "https://feeds.arstechnica.com/arstechnica/index", "source": "arstechnica", "category": "technology"},
    {"url": "https://www.theverge.com/rss/index.xml", "source": "theverge", "category": "technology"},

    # ── Science & Climate ────────────────────────────────────────
    {"url": "https://rss.nytimes.com/services/xml/rss/nyt/Science.xml", "source": "nytimes", "category": "science"},

    # ── General / Breaking ───────────────────────────────────────
    {"url": "https://feeds.reuters.com/reuters/topNews", "source": "reuters", "category": "general"},
    {"url": "https://feeds.bbci.co.uk/news/rss.xml", "source": "bbc", "category": "general"},
    {"url": "https://news.google.com/rss", "source": "google_news", "category": "general"},
]


def _fingerprint(title: str) -> str:
    """Create a deduplication fingerprint for a news title."""
    # Normalize: lowercase, strip punctuation, collapse whitespace
    normalized = re.sub(r"[^a-z0-9\s]", "", title.lower().strip())
    normalized = re.sub(r"\s+", " ", normalized)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _parse_rfc822_date(date_str: str) -> Optional[datetime]:
    """Best-effort parser for RFC-822 dates commonly found in RSS feeds."""
    import email.utils
    try:
        parsed = email.utils.parsedate_to_datetime(date_str)
        return parsed
    except Exception:
        pass
    # Fallback: try ISO format
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except Exception:
        return None


class RSSIngestor:
    """
    Fetches news articles from a curated list of RSS feeds.

    Returns a list of normalized article dicts ready for deduplication
    and AI processing.
    """

    def __init__(self, feeds: Optional[list[dict]] = None, max_age_hours: int = 24):
        self.feeds = feeds or RSS_FEEDS
        self.max_age_hours = max_age_hours
        self._client = httpx.AsyncClient(
            timeout=15.0,
            follow_redirects=True,
            headers={"User-Agent": "NewsAlpha/1.0 (Polymarket Terminal)"},
        )

    async def fetch_all(self) -> list[dict]:
        """
        Fetch articles from all configured RSS feeds concurrently.

        Returns:
            Deduplicated list of article dicts sorted newest-first.
        """
        tasks = [self._fetch_feed(feed) for feed in self.feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles: list[dict] = []
        seen_fingerprints: set[str] = set()

        for result in results:
            if isinstance(result, Exception):
                continue
            for article in result:
                fp = article["fingerprint"]
                if fp not in seen_fingerprints:
                    seen_fingerprints.add(fp)
                    articles.append(article)

        # Sort newest first
        articles.sort(key=lambda a: a.get("published_at") or a["fetched_at"], reverse=True)

        logger.info(f"RSS ingestor fetched {len(articles)} unique articles from {len(self.feeds)} feeds")
        return articles

    async def _fetch_feed(self, feed: dict) -> list[dict]:
        """Fetch and parse a single RSS feed."""
        url = feed["url"]
        source = feed["source"]
        category = feed.get("category", "general")
        articles: list[dict] = []

        try:
            response = await self._client.get(url)
            if response.status_code != 200:
                logger.warning(f"RSS feed {source} returned status {response.status_code}")
                return []

            root = ElementTree.fromstring(response.text)

            # Handle both RSS 2.0 (<item>) and Atom (<entry>) feeds
            items = root.findall(".//item") or root.findall(
                ".//{http://www.w3.org/2005/Atom}entry"
            )

            cutoff = datetime.now(timezone.utc) - timedelta(hours=self.max_age_hours)

            for item in items:
                article = self._parse_item(item, source, category, cutoff)
                if article:
                    articles.append(article)

        except ElementTree.ParseError:
            logger.warning(f"Failed to parse XML from {source} ({url})")
        except httpx.HTTPError as e:
            logger.warning(f"HTTP error fetching {source}: {e}")
        except Exception as e:
            logger.warning(f"Unexpected error fetching {source}: {e}")

        return articles

    def _parse_item(
        self, item: ElementTree.Element, source: str, category: str, cutoff: datetime
    ) -> Optional[dict]:
        """Parse a single RSS item / Atom entry into a normalized dict."""
        # Atom namespace
        atom_ns = "{http://www.w3.org/2005/Atom}"

        # Extract title
        title_el = item.find("title") or item.find(f"{atom_ns}title")
        if title_el is None or not title_el.text:
            return None
        title = title_el.text.strip()
        if len(title) < 10:
            return None

        # Extract link
        link_el = item.find("link") or item.find(f"{atom_ns}link")
        link = None
        if link_el is not None:
            link = link_el.text or link_el.get("href")

        # Extract description / summary
        desc_el = (
            item.find("description")
            or item.find(f"{atom_ns}summary")
            or item.find(f"{atom_ns}content")
        )
        summary = desc_el.text.strip() if desc_el is not None and desc_el.text else None
        # Strip HTML tags from summary
        if summary:
            summary = re.sub(r"<[^>]+>", "", summary).strip()[:500]

        # Extract published date
        pub_el = (
            item.find("pubDate")
            or item.find(f"{atom_ns}published")
            or item.find(f"{atom_ns}updated")
        )
        published_at = None
        if pub_el is not None and pub_el.text:
            published_at = _parse_rfc822_date(pub_el.text.strip())

        # Skip articles older than cutoff
        if published_at and published_at.replace(tzinfo=timezone.utc) < cutoff.replace(tzinfo=timezone.utc):
            return None

        # Extract author
        author_el = item.find("author") or item.find(f"{atom_ns}author")
        author = None
        if author_el is not None:
            name_el = author_el.find(f"{atom_ns}name")
            author = name_el.text if name_el is not None else author_el.text

        return {
            "source": source,
            "source_url": link,
            "title": title,
            "summary": summary,
            "author": author,
            "category": category,
            "published_at": published_at,
            "fingerprint": _fingerprint(title),
            "fetched_at": datetime.now(timezone.utc),
        }

    async def close(self):
        """Close the HTTP client."""
        await self._client.aclose()


# Singleton
rss_ingestor = RSSIngestor()
