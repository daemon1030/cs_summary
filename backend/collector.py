"""4개 소스에서 CS 뉴스 수집 모듈"""

import requests
import feedparser   # arxiv XML 파싱용
from datetime import datetime
from bs4 import BeautifulSoup

"""hackernews, arxiv, github trending, dev.to에서 최신 기사/프로젝트 수집"""
HN_TOP_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"
ARXIV_URL = (
    "http://export.arxiv.org/api/query"
    "?search_query=cat:cs.*&sortBy=submittedDate&sortOrder=descending&max_results=10"
)
GITHUB_URL = "https://github.com/trending"
DEVTO_URL = "https://dev.to/api/articles?tag=programming&per_page=10"

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; CSNewsDashboard/1.0)"}


def fetch_hackernews(limit: int = 10) -> list[dict]:
    """Hacker News 상위 기사 수집. url 없는 Ask HN 글은 url=None으로 처리"""
    try:
        resp = requests.get(HN_TOP_URL, timeout=10)
        resp.raise_for_status()     # HTTP 오류 발생 시 예외 발생
        ids = resp.json()[:30]      # 상위 30개 ID 중에서 limit만큼 수집
    except Exception as e:
        print(f"[HN] 목록 수집 실패: {e}")
        return []

    articles = []
    for story_id in ids:
        if len(articles) >= limit:
            break
        try:
            """HN 기사 세부 요청"""
            item_resp = requests.get(HN_ITEM_URL.format(story_id), timeout=10)
            item_resp.raise_for_status()
            item = item_resp.json()         # 바디만 파싱해서 딕셔너리로 반환

            """기사 유형이 'story'이고 제목이 있는 경우에만 수집"""
            if item.get("type") != "story" or not item.get("title"):
                continue

            published_at = datetime.fromtimestamp(item["time"]).isoformat() if item.get("time") else None
            articles.append({
                "title": item["title"],
                "url": item.get("url"),
                "source": "hackernews",
                "published_at": published_at,
                "content": item.get("title", ""),       #HN은 본문이 없으므로 제목을 content로 저장
            })
        except Exception as e:
            print(f"[HN] 아이템 {story_id} 수집 실패: {e}")
            continue

    return articles


def fetch_arxiv(limit: int = 10) -> list[dict]:
    """arxiv CS 분야 최신 논문 수집. feedparser로 Atom XML 파싱"""
    try:
        feed = feedparser.parse(ARXIV_URL)
        articles = []
        for entry in feed.entries[:limit]:      # limit개 논문 수집
            articles.append({
                "title": entry.get("title", "").replace("\n", " ").strip(),
                "url": entry.get("link"),
                "source": "arxiv",
                "published_at": entry.get("published"),
                "content": entry.get("summary", "")[:1000],
            })
        return articles
    except Exception as e:
        print(f"[arxiv] 수집 실패: {e}")
        return []


def fetch_github_trending() -> list[dict]:
    """GitHub Trending 페이지 크롤링 (article.Box-row 선택자, 2025년 기준)"""
    try:
        resp = requests.get(GITHUB_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")      #BeautifulSoup로 HTML 파싱

        articles = []
        for repo in soup.select("article.Box-row"):     #각 트렌딩 리포지토리는 article.Box-row 요소로 감싸져 있음
            try:
                h2 = repo.select_one("h2 a")
                if not h2:
                    continue
                name = h2.get_text(strip=True).replace("\n", "").replace(" ", "")
                href = h2.get("href", "")
                url = f"https://github.com{href}" if href else None

                desc_el = repo.select_one("p.col-9") or repo.select_one("p")
                description = desc_el.get_text(strip=True) if desc_el else ""

                articles.append({
                    "title": name,
                    "url": url,
                    "source": "github",
                    "published_at": datetime.now().isoformat(),
                    "content": f"{name}: {description}",
                })
            except Exception:
                continue

        return articles
    except Exception as e:
        print(f"[GitHub] 수집 실패: {e}")
        return []


def fetch_devto(limit: int = 10) -> list[dict]:
    """Dev.to API에서 프로그래밍 관련 최신 글 수집"""
    try:
        resp = requests.get(DEVTO_URL, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        articles = []
        for item in data[:limit]:
            description = item.get("description") or item.get("body_markdown", "")
            articles.append({
                "title": item.get("title", ""),
                "url": item.get("url"),
                "source": "devto",
                "published_at": item.get("published_at"),
                "content": description[:500],
            })
        return articles
    except Exception as e:
        print(f"[Dev.to] 수집 실패: {e}")
        return []


def collect_all() -> list[dict]:
    """4개 소스 전체 수집 후 통합 리스트 반환. 개별 소스 실패는 무시"""
    results = []

    for fetcher, name in [
        (fetch_hackernews, "Hacker News"),
        (fetch_arxiv, "arxiv"),
        (fetch_github_trending, "GitHub Trending"),
        (fetch_devto, "Dev.to"),
    ]:
        try:
            items = fetcher()
            print(f"[{name}] {len(items)}건 수집")
            results.extend(items)
        except Exception as e:
            print(f"[{name}] 수집 중 예외 발생: {e}")

    return results
