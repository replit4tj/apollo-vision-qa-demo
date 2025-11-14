import { useState } from 'react'
import './ReviewView.css'

export default function ReviewView() {
  const [filter, setFilter] = useState({
    sku: '',
    result: '',
    reason: '',
  })

  return (
    <div className="review-view">
      <div className="filter-bar">
        <h2>Review Inspections</h2>
        <div className="filters">
          <input
            type="text"
            placeholder="Filter by SKU"
            value={filter.sku}
            onChange={(e) => setFilter({ ...filter, sku: e.target.value })}
          />
          <select
            value={filter.result}
            onChange={(e) => setFilter({ ...filter, result: e.target.value })}
          >
            <option value="">All Results</option>
            <option value="PASS">PASS</option>
            <option value="FAIL">FAIL</option>
          </select>
          <button className="btn-export">Export CSV</button>
        </div>
      </div>

      <div className="gallery-placeholder">
        <p>
          Review functionality placeholder.
          <br />
          In production, this would show a filterable gallery of inspection
          results with side-by-side raw/overlay images.
        </p>
      </div>
    </div>
  )
}
