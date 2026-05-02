import KeywordChips from './KeywordChips'

function formatDate(dateStr) {
  if (!dateStr) return ''
  try {
    return new Date(dateStr).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' })
  } catch {
    return ''
  }
}

export default function ArticleCard({ article, onClick }) {
  const source = article.source || 'unknown'
  return (
    <div className="article-card" onClick={() => onClick(article)}>
      <div className="card-header">
        <span className={`source-badge ${source}`}>{source}</span>
        <span className="card-date">{formatDate(article.published_at)}</span>
      </div>
      <div className="card-title">{article.title}</div>
      {article.summary && article.summary !== '요약 없음' && article.summary !== '요약 실패' && (
        <div className="card-summary">{article.summary}</div>
      )}
      <KeywordChips keywords={article.keywords} />
      <div className="card-footer">
        <span className="category-tag">{article.category || 'Other'}</span>
      </div>
    </div>
  )
}
