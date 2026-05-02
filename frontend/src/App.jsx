import { useState, useEffect, useCallback } from 'react'
import ArticleCard from './components/ArticleCard'
import CategoryFilter from './components/CategoryFilter'
import SummaryModal from './components/SummaryModal'
import StatsPanel from './components/StatsPanel'

const API = '/api'

export default function App() {
  const [articles, setArticles] = useState([])
  const [stats, setStats] = useState(null)
  const [selectedCategory, setSelectedCategory] = useState(null)
  const [selectedArticle, setSelectedArticle] = useState(null)
  const [loading, setLoading] = useState(true)
  const [collecting, setCollecting] = useState(false)
  const [error, setError] = useState(null)

  const fetchArticles = useCallback(async (category) => {
    setLoading(true)
    setError(null)
    try {
      const params = new URLSearchParams({ limit: '100' })
      if (category) params.append('category', category)
      const res = await fetch(`${API}/articles?${params}`)
      if (!res.ok) throw new Error(`서버 오류: ${res.status}`)
      setArticles(await res.json())
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API}/stats`)
      if (res.ok) setStats(await res.json())
    } catch {
      // stats is non-critical
    }
  }

  useEffect(() => {
    fetchArticles(selectedCategory)
    fetchStats()
  }, [selectedCategory, fetchArticles])

  const handleCollect = async () => {
    setCollecting(true)
    setError(null)
    try {
      const res = await fetch(`${API}/collect`, { method: 'POST' })
      if (!res.ok) throw new Error(`수집 실패: ${res.status}`)
      const data = await res.json()
      alert(`수집 완료! 신규 ${data.stats?.new ?? 0}건 저장됨`)
      fetchArticles(selectedCategory)
      fetchStats()
    } catch (e) {
      setError(e.message)
    } finally {
      setCollecting(false)
    }
  }

  const handleCategoryChange = (cat) => {
    setSelectedCategory(cat)
  }

  return (
    <>
      <header className="header">
        <h1>CS 뉴스 대시보드</h1>
        <button className="collect-btn" onClick={handleCollect} disabled={collecting}>
          {collecting ? '수집 중...' : '뉴스 수집'}
        </button>
      </header>

      <StatsPanel stats={stats} />

      <CategoryFilter selected={selectedCategory} onChange={handleCategoryChange} />

      {error && <div className="error-msg">{error}</div>}

      {loading ? (
        <div className="loading">불러오는 중...</div>
      ) : articles.length === 0 ? (
        <div className="empty-msg">
          기사가 없습니다. "뉴스 수집" 버튼을 눌러 수집을 시작하세요.
        </div>
      ) : (
        <div className="articles-grid">
          {articles.map((article) => (
            <ArticleCard
              key={article.id}
              article={article}
              onClick={setSelectedArticle}
            />
          ))}
        </div>
      )}

      <SummaryModal
        article={selectedArticle}
        onClose={() => setSelectedArticle(null)}
      />
    </>
  )
}
