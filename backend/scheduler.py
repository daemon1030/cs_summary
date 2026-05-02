import threading

"""APScheduler를 사용하여 매일 새벽 2시에 뉴스 수집 및 요약 파이프라인을 자동으로 실행하는 모듈"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from backend.collector import collect_all
from backend.summarizer import summarize_article
from backend.database import article_exists, insert_article, get_unsummarized, update_summary

"""스케줄러 인스턴스 생성. Asia/Seoul 타임존으로 설정"""
scheduler = BackgroundScheduler(timezone="Asia/Seoul")


_collecting = False                 #수집 중복 방지 플래그
_summarizing = False                #요약 중복 방지 플래그
_collect_lock = threading.Lock()    #수집 플래그 보호용 락


def collect_and_save() -> dict:
    """수집 → 중복 제거 → 즉시 DB 저장 (요약 없이). 빠르게 완료됨"""
    global _collecting
    with _collect_lock:
        if _collecting:
            return {"status": "already_running"}
        _collecting = True          #수집 시작 플래그 설정

    try:
        print("[파이프라인] 뉴스 수집 시작")
        raw_articles = collect_all()        #전체 수집된 기사 리스트 (딕셔너리 형태)
        print(f"[파이프라인] 전체 수집: {len(raw_articles)}건")

        new_articles = [
            a for a in raw_articles
            # URL이 없거나, URL이 있지만 DB에 없는 경우만 신규 기사로 간주
            if a.get("url") is None or not article_exists(a["url"])
        ]
        print(f"[파이프라인] 신규 기사: {len(new_articles)}건")

        saved_count = 0
        """신규 기사만 DB에 저장 (url이 없는 경우도 저장됨)"""
        for a in new_articles:
            try:
                insert_article(
                    title=a["title"],
                    url=a.get("url"),                   #URL이 없는 경우 None으로 저장
                    source=a["source"],
                    summary=None,
                    category=None,
                    keywords=[],
                    published_at=a.get("published_at"), #수집된 날짜가 없는 경우 None으로 저장
                    content=a.get("content", ""),       #수집된 내용이 없는 경우 빈 문자열로 저장
                )
                saved_count += 1
            except Exception as e:
                print(f"[파이프라인] DB 저장 실패 - {a.get('title', '')[:30]}: {e}")

        print(f"[파이프라인] {saved_count}건 저장 완료. 백그라운드 요약 시작...")
        threading.Thread(target=summarize_pending, daemon=True).start()
        """백그라운드에서 요약 처리 시작. 요약은 별도의 스레드에서 실행, daemon=True로 설정하여 메인 프로세스 종료 시 자동 종료"""

        return {"total_fetched": len(raw_articles), "new": len(new_articles), "saved": saved_count}
    finally:
        _collecting = False


def summarize_pending() -> None:
    """DB에서 요약이 안된 기사를 꺼내 Gemini로 요약하고 업데이트"""
    global _summarizing
    if _summarizing:
        return
    _summarizing = True

    try:        
        articles = get_unsummarized(limit=50)
        print(f"[요약] 미요약 기사 {len(articles)}건 처리 시작")
        for i, a in enumerate(articles):
            print(f"[요약] {i + 1}/{len(articles)}: {a['title'][:50]}")
            result = summarize_article(a["title"], a.get("content", ""))
            try:
                update_summary(a["id"], result["summary"], result["category"], result["keywords"])
            except Exception as e:
                print(f"[요약] DB 업데이트 실패 - {e}")
        print("[요약] 완료")
    finally:
        _summarizing = False


def run_pipeline() -> dict:
    """수집 + 저장 후 백그라운드 요약까지 실행하는 전체 파이프라인"""
    return collect_and_save()


def start_scheduler() -> None:
    """스케줄러 시작. 매일 02:00 (Asia/Seoul) 파이프라인 자동 실행"""
    scheduler.add_job(
        run_pipeline,
        trigger=CronTrigger(hour=2, minute=0, timezone="Asia/Seoul"),
        id="daily_collect",
        replace_existing=True,
    )
    scheduler.start()
    print("[스케줄러] 시작됨 - 매일 02:00 KST 자동 수집")


def stop_scheduler() -> None:
    """스케줄러 종료 (FastAPI shutdown 이벤트에서 호출)"""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        print("[스케줄러] 종료됨")
