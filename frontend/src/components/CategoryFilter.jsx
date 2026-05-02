const CATEGORIES = ['전체', 'AI/ML', 'Web', 'Security', 'DevOps', 'Research', 'Open Source', 'Other']

export default function CategoryFilter({ selected, onChange }) {
  return (
    <div className="category-filter">
      {CATEGORIES.map((cat) => (
        <button
          key={cat}
          className={selected === (cat === '전체' ? null : cat) ? 'active' : ''}
          onClick={() => onChange(cat === '전체' ? null : cat)}
        >
          {cat}
        </button>
      ))}
    </div>
  )
}
