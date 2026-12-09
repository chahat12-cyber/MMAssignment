export default function DashboardHeader({ live }) {
  return (
    <header className="topbar">
      <div className="brand">
        <div className="brand-mark">M</div>
        <div>
          <p className="eyebrow">MERCHANT ANALYTICS</p>
          <h1>Sales overview</h1>
        </div>
      </div>
      <span className={`live ${live === 'Live' ? 'online' : ''}`}>
        <span className="live-dot" />{live}
      </span>
    </header>
  )
}
