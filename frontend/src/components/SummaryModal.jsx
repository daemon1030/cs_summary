import { useEffect } from 'react'
import KeywordChips from './KeywordChips'

function formatDate(dateStr) {
  if (!dateStr) return ''
  try {
    return new Date(dateStr).toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' })
  } catch {
    return ''
  }
}

export default function SummaryModal({ article, onClose }) {
  useEffect(() => {
    const handler = (e) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [onClose])

  if (!article) return null

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">{article.title}</div>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>
        <div className="modal-meta">
          <span className={`source-badge ${article.source}`}>{article.source}</span>
          <span className="category-tag">{article.category || 'Other'}</span>
          <span className="card-date">{formatDate(article.published_at)}</span>
        </div>
        {article.summary && (
          <div className="modal-summary">{article.summary}</div>
        )}
        <KeywordChips keywords={article.keywords} />
        {article.url && (
          <a className="modal-link" href={article.url} target="_blank" rel="noreferrer">
            원문 보기 →
          </a>
        )}
      </div>
    </div>
  )
}
