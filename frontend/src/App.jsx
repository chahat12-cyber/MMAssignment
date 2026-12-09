import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { api, getToken } from './api'
import CategoryChart from './components/CategoryChart'
import DashboardFilters from './components/DashboardFilters'
import DashboardHeader from './components/DashboardHeader'
import KpiCards from './components/KpiCards'
import TransactionsTable from './components/TransactionsTable'

const EMPTY_TRANSACTIONS = { items: [], total: 0, total_pages: 0 }

function App() {
  const [reportDate, setReportDate] = useState('2026-12-06')
  const [region, setRegion] = useState('')
  const [summary, setSummary] = useState(null)
  const [transactions, setTransactions] = useState(EMPTY_TRANSACTIONS)
  const [page, setPage] = useState(1)
  const [sortBy, setSortBy] = useState('sale_date')
  const [sortDir, setSortDir] = useState('desc')
  const [category, setCategory] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [live, setLive] = useState('Reconnecting')
  const refreshTimer = useRef(null)
  const reconnectTimer = useRef(null)

  const refreshSummary = useCallback(async (silent = false) => {
    if (!silent) setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams({ report_date: reportDate })
      if (region) params.set('region', region)
      setSummary(await api(`/api/v1/sales/summary?${params}`))
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      if (!silent) setLoading(false)
    }
  }, [reportDate, region])

  const refreshTransactions = useCallback(async (silent = false) => {
    if (!silent) setLoading(true)
    try {
      const params = new URLSearchParams({
        page: String(page),
        page_size: '25',
        sort_by: sortBy,
        sort_dir: sortDir
      })
      if (category) params.set('category', category)
      setTransactions(await api(`/api/v1/sales/transactions?${params}`))
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      if (!silent) setLoading(false)
    }
  }, [page, sortBy, sortDir, category])

  useEffect(() => { refreshSummary() }, [refreshSummary])
  useEffect(() => { refreshTransactions() }, [refreshTransactions])

  useEffect(() => {
    let stopped = false
    let controller
    let retryDelay = 500

    const connect = async () => {
      if (stopped) return
      setLive('Reconnecting')
      controller = new AbortController()
      try {
        const response = await fetch('/api/v1/sales/events', {
          headers: { Authorization: `Bearer ${getToken()}` },
          signal: controller.signal
        })
        if (!response.ok) throw new Error(`Live stream failed (${response.status})`)

        setLive('Live')
        retryDelay = 500
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        while (!stopped) {
          const { value, done } = await reader.read()
          if (done) break
          buffer += decoder.decode(value, { stream: true })
          if (!buffer.includes('\n\n')) continue

          const chunks = buffer.split('\n\n')
          buffer = chunks.pop() || ''
          if (chunks.some(chunk => chunk.startsWith('event: sale'))) {
            clearTimeout(refreshTimer.current)
            refreshTimer.current = setTimeout(() => {
              refreshSummary(true)
              refreshTransactions(true)
            }, 750)
          }
        }
      } catch {
        if (!stopped) setLive('Reconnecting')
      }

      if (!stopped) {
        retryDelay = Math.min(retryDelay * 2, 15000)
        reconnectTimer.current = setTimeout(connect, retryDelay)
      }
    }

    connect()
    return () => {
      stopped = true
      clearTimeout(refreshTimer.current)
      clearTimeout(reconnectTimer.current)
      controller?.abort()
    }
  }, [refreshSummary, refreshTransactions])

  const totals = useMemo(() => {
    const rows = summary?.categories || []
    const mtd = rows.reduce((total, row) => total + row.mtd_amount, 0)
    const lmtd = rows.reduce((total, row) => total + (row.lmtd_amount || 0), 0)
    return { mtd, lmtd, change: lmtd ? ((mtd - lmtd) / lmtd) * 100 : null }
  }, [summary])

  const handleSort = column => {
    if (sortBy === column) setSortDir(direction => direction === 'asc' ? 'desc' : 'asc')
    else {
      setSortBy(column)
      setSortDir('asc')
    }
  }

  const handleCategoryChange = value => {
    setCategory(value)
    setPage(1)
  }

  return (
    <main>
      <DashboardHeader live={live} />
      <DashboardFilters
        reportDate={reportDate}
        region={region}
        onDateChange={setReportDate}
        onRegionChange={setRegion}
      />

      {loading && <div className="state">Loading sales data...</div>}
      {error && <div className="state error" role="alert">{error}</div>}
      {!loading && !error && summary?.categories.length === 0 && (
        <div className="state">No sales found for these filters.</div>
      )}

      {summary?.categories.length > 0 && (
        <>
          <KpiCards totals={totals} />
          <CategoryChart categories={summary.categories} />
        </>
      )}

      <TransactionsTable
        transactions={transactions}
        category={category}
        onCategoryChange={handleCategoryChange}
        sortBy={sortBy}
        sortDir={sortDir}
        onSort={handleSort}
        page={page}
        onPageChange={setPage}
      />
    </main>
  )
}

export default App
