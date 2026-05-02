"""Google Gemini API를 사용한 기사 요약/분류/키워드 추출 모듈"""

import os
import json
import time
import re

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

VALID_CATEGORIES = {"AI/ML", "Web", "Security", "DevOps", "Research", "Open Source", "Other"}

PROMPT_TEMPLATE = """다음 기사를 분석하고, 반드시 아래 JSON 형식으로만 응답하세요. 마크다운 코드블록(```json)은 사용하지 마세요.

제목: {title}
내용: {content}

응답 형식:
{{
  "summary": "한국어로 3-4문장 요약",
  "category": "AI/ML | Web | Security | DevOps | Research | Open Source | Other 중 하나",
  "keywords": ["키워드1", "키워드2", "키워드3"]
}}"""


def _strip_json_fences(text: str) -> str:
    """응답 텍스트에서 ```json ... ``` 마크다운 코드 블록 제거"""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*```$", "", text, flags=re.MULTILINE)
    return text.strip()


def summarize_article(title: str, content: str) -> dict:
    """단일 기사 요약/분류/키워드 추출. 실패 시 기본값 딕셔너리 반환"""
    prompt = PROMPT_TEMPLATE.format(
        title=title,
        content=content[:1500],
    )

    try:
        """Gemini API 호출. 응답에서 JSON 부분만 추출하여 파싱"""
        response = model.generate_content(prompt)
        raw = response.text
        cleaned = _strip_json_fences(raw)
        data = json.loads(cleaned)

        summary = str(data.get("summary", "요약 없음"))[:500]

        category = data.get("category", "Other")
        if category not in VALID_CATEGORIES:
            category = "Other"

        keywords = data.get("keywords", [])
        if not isinstance(keywords, list):
            keywords = []
        keywords = [str(k) for k in keywords[:5]]

        time.sleep(8)
        return {"summary": summary, "category": category, "keywords": keywords}

    except json.JSONDecodeError:
        print(f"[Gemini] JSON 파싱 실패 - 제목: {title[:50]}")
        time.sleep(8)
        return {"summary": "파싱 실패", "category": "Other", "keywords": []}

    except Exception as e:
        print(f"[Gemini] 요약 실패 - {e}")
        time.sleep(90)
        return {"summary": "요약 실패", "category": "Other", "keywords": []}


def process_articles(articles: list[dict]) -> list[dict]:
    """수집된 기사 리스트 전체에 요약 적용. 각 기사 딕셔너리에 summary/category/keywords 추가"""
    for i, article in enumerate(articles):
        print(f"[Gemini] {i + 1}/{len(articles)} 처리 중: {article['title'][:50]}")
        result = summarize_article(article["title"], article.get("content", ""))
        article.update(result)
    return articles
