"""SQLite 데이터베이스 초기화 및 CRUD 모듈"""

import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "news.db"


def get_connection() -> sqlite3.Connection:
    """DB 연결 객체 반환 (row_factory = sqlite3.Row 설정)"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """articles 테이블 및 인덱스 생성 (없을 경우에만)"""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT    NOT NULL,
                url          TEXT,
                source       TEXT    NOT NULL,
                summary      TEXT,
                category     TEXT,
                keywords     TEXT,
                content      TEXT,
                published_at TEXT,
                created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
            )
        """)
        # 기존 DB에 content 컬럼이 없을 경우 추가
        try:
            conn.execute("ALTER TABLE articles ADD COLUMN content TEXT")
        except Exception:
            pass
        conn.execute("CREATE INDEX IF NOT EXISTS idx_source ON articles(source)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_category ON articles(category)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON articles(created_at)")
        conn.commit()


def article_exists(url: str) -> bool:
    """동일 URL 기사가 이미 존재하는지 확인 (중복 수집 방지). url=None이면 False 반환"""
    if url is None:
        return False
    with get_connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM articles WHERE url = ? LIMIT 1", (url,)
        ).fetchone()
        return row is not None


def insert_article(
    title: str,
    url: str | None,
    source: str,
    summary: str | None,
    category: str | None,
    keywords: list,
    published_at: str | None,
    content: str = "",
) -> int:
    """기사 1건 삽입. keywords는 JSON 직렬화하여 저장. 삽입된 row id 반환"""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO articles (title, url, source, summary, category, keywords, published_at, content)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (title, url, source, summary, category, json.dumps(keywords, ensure_ascii=False), published_at, content),
        )
        conn.commit()
        return cursor.lastrowid


def update_summary(article_id: int, summary: str, category: str, keywords: list) -> None:
    """기사 요약/카테고리/키워드 업데이트"""
    with get_connection() as conn:
        conn.execute(
            "UPDATE articles SET summary=?, category=?, keywords=? WHERE id=?",
            (summary, category, json.dumps(keywords, ensure_ascii=False), article_id),
        )
        conn.commit()


def get_unsummarized(limit: int = 50) -> list[dict]:
    """요약이 없는 기사 목록 반환 (content 포함)"""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, content FROM articles WHERE summary IS NULL LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def _row_to_dict(row: sqlite3.Row) -> dict:
    """sqlite3.Row를 dict로 변환하고 keywords를 JSON 역직렬화. content는 제외"""
    d = dict(row)
    try:
        d["keywords"] = json.loads(d["keywords"]) if d["keywords"] else []
    except (json.JSONDecodeError, TypeError):
        d["keywords"] = []
    d.pop("content", None)
    return d


def get_articles(
    source: str | None = None,
    category: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """기사 목록 조회. source/category 필터 선택적 적용. 최신 순 정렬"""
    query = "SELECT * FROM articles WHERE 1=1"
    params: list = []

    if source:
        query += " AND source = ?"
        params.append(source)
    if category:
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(r) for r in rows]


def get_article_by_id(article_id: int) -> dict | None:
    """단일 기사 조회. 없으면 None 반환"""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM articles WHERE id = ?", (article_id,)
        ).fetchone()
        return _row_to_dict(row) if row else None


def get_stats() -> dict:
    """카테고리별, 소스별 기사 수 및 전체/오늘 통계 반환"""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
        today = conn.execute(
            "SELECT COUNT(*) FROM articles WHERE DATE(created_at) = DATE('now')"
        ).fetchone()[0]

        by_category = {
            row[0]: row[1]
            for row in conn.execute(
                "SELECT category, COUNT(*) FROM articles WHERE category IS NOT NULL GROUP BY category"
            ).fetchall()
        }

        by_source = {
            row[0]: row[1]
            for row in conn.execute(
                "SELECT source, COUNT(*) FROM articles GROUP BY source"
            ).fetchall()
        }

    return {
        "total": total,
        "today": today,
        "by_category": by_category,
        "by_source": by_source,
    }
