import { formatMoney } from '../format'

export default function KpiCards({ totals }) {
  const isPositive = (totals.change || 0) >= 0
  return (
    <section className="kpis">
      <article>
        <div className="kpi-label"><span>MTD sales</span><span className="metric-icon">↗</span></div>
        <strong>{formatMoney(totals.mtd)}</strong>
        <p>Current period</p>
      </article>
      <article>
        <div className="kpi-label"><span>LMTD sales</span><span className="metric-icon muted">↙</span></div>
        <strong>{formatMoney(totals.lmtd)}</strong>
        <p>Previous period</p>
      </article>
      <article>
        <div className="kpi-label">
          <span>MTD % change</span>
          <span className={`metric-icon ${isPositive ? 'positive' : 'negative'}`}>{isPositive ? '↗' : '↘'}</span>
        </div>
        <strong>{totals.change == null ? 'N/A' : `${totals.change.toFixed(2)}%`}</strong>
        <p>Vs. last month</p>
      </article>
    </section>
  )
}
