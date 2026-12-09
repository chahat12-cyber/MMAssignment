import { formatMoney } from '../format'

const columns = [
  ['sale_id', 'ID'],
  ['sale_date', 'Date'],
  ['product_name', 'Product'],
  ['category', 'Category'],
  ['store_name', 'Store'],
  ['region', 'Region'],
  ['quantity', 'Qty'],
  ['net_amount', 'Amount']
]

const categories = ['Electronics', 'Apparel', 'Home', 'Grocery', 'Seasonal']

export default function TransactionsTable({
  transactions,
  category,
  onCategoryChange,
  sortBy,
  sortDir,
  onSort,
  page,
  onPageChange
}) {
  return (
    <section className="card">
      <div className="table-title">
        <h2>Transactions</h2>
        <label>Category
          <select value={category} onChange={event => onCategoryChange(event.target.value)}>
            <option value="">All categories</option>
            {categories.map(item => <option key={item}>{item}</option>)}
          </select>
        </label>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              {columns.map(([key, label]) => (
                <th key={key}>
                  <button onClick={() => onSort(key)}>
                    {label}{sortBy === key ? (sortDir === 'asc' ? ' ▲' : ' ▼') : ''}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {transactions.items.map(row => (
              <tr key={row.sale_id}>
                <td>{row.sale_id}</td>
                <td>{row.sale_date}</td>
                <td>{row.product_name}</td>
                <td>{row.category}</td>
                <td>{row.store_name}</td>
                <td>{row.region}</td>
                <td>{row.quantity}</td>
                <td>{formatMoney(row.net_amount)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="pagination">
        <button disabled={page <= 1} onClick={() => onPageChange(page - 1)}>Previous</button>
        <span>Page {page} of {transactions.total_pages || 1}</span>
        <button
          disabled={page >= transactions.total_pages}
          onClick={() => onPageChange(page + 1)}
        >
          Next
        </button>
      </div>
    </section>
  )
}
