export default function KeywordChips({ keywords }) {
  if (!keywords || keywords.length === 0) return null
  return (
    <div className="keywords">
      {keywords.map((kw, i) => (
        <span key={i} className="keyword-chip">{kw}</span>
      ))}
    </div>
  )
}
