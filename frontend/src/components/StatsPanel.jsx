export default function StatsPanel({ stats }) {
  if (!stats) return null

  const categories = Object.entries(stats.by_category || {}).sort((a, b) => b[1] - a[1])
  const maxCount = categories.length > 0 ? categories[0][1] : 1

  return (
    <div className="stats-panel">
      <div className="stat-item">
        <span className="stat-label">전체 기사</span>
        <span className="stat-value">{stats.total ?? 0}</span>
      </div>
      <div className="stat-item">
        <span className="stat-label">오늘 수집</span>
        <span className="stat-value">{stats.today ?? 0}</span>
      </div>
      {categories.length > 0 && (
        <>
          <div className="stats-divider" />
          <div className="stats-categories">
            {categories.map(([cat, count]) => (
              <div key={cat} className="stats-cat-bar">
                <div
                  className="bar"
                  style={{ width: `${Math.max(20, (count / maxCount) * 80)}px` }}
                />
                <span className="bar-label">{cat} ({count})</span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
