import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from 'recharts'

export default function CategoryChart({ categories }) {
  return (
    <section className="chart card">
      <div className="card-heading">
        <div><p className="eyebrow">PERFORMANCE</p><h2>Category comparison</h2></div>
        <div className="legend"><span className="mtd">MTD</span><span className="lmtd">LMTD</span></div>
      </div>
      <div className="chart-area">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={categories}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="category" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="mtd_amount" name="MTD" fill="#2563eb" />
            <Bar dataKey="lmtd_amount" name="LMTD" fill="#93c5fd" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}
