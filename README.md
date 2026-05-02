# CS 뉴스 대시보드

Hacker News, arxiv, GitHub Trending, Dev.to에서 CS 뉴스를 자동 수집하고 Gemini AI로 한국어 요약해주는 대시보드.

## 기술 스택

- **백엔드**: FastAPI, SQLite, APScheduler
- **AI**: Google Gemini API (gemini-2.0-flash)
- **프론트엔드**: React (Vite)

## 시작하기

### 1. 환경변수 설정

`.env` 파일 생성 후 Gemini API 키 입력 ([aistudio.google.com](https://aistudio.google.com) 발급):

```
GEMINI_API_KEY=your_gemini_api_key_here
```

### 2. 백엔드 실행

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

### 3. 프론트엔드 실행

```bash
cd frontend
npm install
npm run dev
```

### 4. 뉴스 수집

```bash
curl -X POST http://localhost:8000/collect
```

브라우저에서 `http://localhost:5173` 접속.

## 수집 소스

| 소스 | 내용 |
|---|---|
| Hacker News | 개발자 커뮤니티 핫이슈 |
| arxiv | CS/AI 최신 논문 |
| GitHub Trending | 뜨는 오픈소스 레포 |
| Dev.to | 개발자 블로그 트렌드 |

매일 새벽 2시(KST)에 자동 수집됩니다.
