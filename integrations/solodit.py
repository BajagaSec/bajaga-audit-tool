import httpx
from bs4 import BeautifulSoup
from config import SOLODIT_BASE_URL


class SolodictClient:
    """Search Solodit.xyz for past audit findings to use as AI context."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (compatible; bajaga-audit-tool/1.0)",
        "Accept": "application/json, text/html",
    }

    def search(self, query: str, limit: int = 5) -> list[dict]:
        """Return a list of past findings relevant to the query."""
        results = self._try_api(query, limit)
        if not results:
            results = self._try_scrape(query, limit)
        return results

    def _try_api(self, query: str, limit: int) -> list[dict]:
        try:
            url = f"{SOLODIT_BASE_URL}/api/findings"
            resp = httpx.get(
                url,
                params={"q": query, "limit": limit},
                headers=self.HEADERS,
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                # Handle both list and paginated response shapes
                items = data if isinstance(data, list) else data.get("results", data.get("data", []))
                return [self._normalize_api(item) for item in items[:limit]]
        except Exception:
            pass
        return []

    def _try_scrape(self, query: str, limit: int) -> list[dict]:
        try:
            url = f"{SOLODIT_BASE_URL}/search"
            resp = httpx.get(
                url,
                params={"query": query},
                headers={**self.HEADERS, "Accept": "text/html"},
                timeout=10,
                follow_redirects=True,
            )
            if resp.status_code != 200:
                return []
            soup = BeautifulSoup(resp.text, "lxml")
            findings = []
            # Solodit renders finding cards — grab title + severity + description
            for card in soup.select("[class*='finding'], [class*='issue'], article")[:limit]:
                title_el = card.select_one("h2, h3, [class*='title']")
                severity_el = card.select_one("[class*='severity'], [class*='badge']")
                desc_el = card.select_one("p, [class*='description'], [class*='body']")
                link_el = card.select_one("a[href]")
                if not title_el:
                    continue
                findings.append({
                    "title": title_el.get_text(strip=True),
                    "severity": severity_el.get_text(strip=True).upper() if severity_el else "UNKNOWN",
                    "description": desc_el.get_text(strip=True)[:500] if desc_el else "",
                    "url": SOLODIT_BASE_URL + link_el["href"] if link_el else "",
                    "platform": "solodit",
                })
            return findings
        except Exception:
            pass
        return []

    def _normalize_api(self, item: dict) -> dict:
        return {
            "title": item.get("title", ""),
            "severity": str(item.get("severity", "")).upper(),
            "description": item.get("description", item.get("body", ""))[:500],
            "url": item.get("url", item.get("link", "")),
            "platform": item.get("platform", item.get("contest", "solodit")),
        }


solodit = SolodictClient()
