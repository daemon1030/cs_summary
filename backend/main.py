"""FastAPI 서버 진입점. CORS 설정, API 라우터, 스케줄러 생명주기 관리"""

import sys
from contextlib import asynccontextmanager

# Windows cp949 콘솔에서 유니코드 문자 출력 시 발생하는 인코딩 오류 방지
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from backend import database
from backend import scheduler as sched
from backend.scheduler import run_pipeline

"""환경 변수 로드: .env 파일에서 API 키 등 민감한 정보 관리"""
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작 시 DB 초기화 및 스케줄러 시작, 종료 시 스케줄러 정지"""
    database.init_db()
    sched.start_scheduler()
    yield
    sched.stop_scheduler()


app = FastAPI(title="CS News Dashboard", version="1.0.0", lifespan=lifespan)


"""CORS 설정: 프론트엔드가 localhost:5173에서 실행된다고 가정"""
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/articles")
def list_articles(
    source: str | None = Query(None, description="소스 필터 (hackernews, arxiv, github, devto)"),
    category: str | None = Query(None, description="카테고리 필터"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """기사 목록 조회. source/category 필터 선택적 적용"""
    return database.get_articles(source=source, category=category, limit=limit, offset=offset)


@app.get("/articles/{article_id}")
def get_article(article_id: int):
    """단일 기사 조회"""
    article = database.get_article_by_id(article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="기사를 찾을 수 없습니다")
    return article


@app.post("/collect")
def collect_now():
    """뉴스 수집 후 즉시 DB에 저장. Gemini 요약은 백그라운드에서 자동 처리"""
    try:
        stats = run_pipeline()
        if stats.get("status") == "already_running":
            return {"status": "already_running", "message": "이미 수집 중입니다"}
        return {"status": "ok", "stats": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"수집 실패: {str(e)}")


@app.get("/stats")
def get_stats():
    """전체/오늘 기사 수, 카테고리별, 소스별 통계 반환"""
    return database.get_stats()
