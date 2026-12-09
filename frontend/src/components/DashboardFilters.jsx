const regions = ['North', 'South', 'West', 'East', 'Central', 'Northeast']

export default function DashboardFilters({ reportDate, region, onDateChange, onRegionChange }) {
  return (
    <section className="filters">
      <div className="filter-heading">
        <p className="eyebrow">REPORTING PERIOD</p>
        <strong>{reportDate}</strong>
      </div>
      <label>
        <span>Reporting date</span>
        <input type="date" value={reportDate} onChange={event => onDateChange(event.target.value)} />
      </label>
      <label>
        <span>Region</span>
        <select value={region} onChange={event => onRegionChange(event.target.value)}>
          <option value="">All regions</option>
          {regions.map(item => <option key={item}>{item}</option>)}
        </select>
      </label>
    </section>
  )
}
