import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import App from './App'

vi.mock('./api', () => ({
  getToken: () => 'admin',
  api: vi.fn()
}))

import { api } from './api'

test('renders KPI cards', async () => {
  api.mockImplementation(path => {
    if (path.includes('/summary')) return Promise.resolve({
      categories: [{ category: 'Electronics', mtd_amount: 100, lmtd_amount: 80, mtd_quantity: 3, absolute_change: 20, percentage_change: 25, mtd_share: 100 }]
    })
    return Promise.resolve({ items: [], total: 0, total_pages: 0 })
  })
  render(<App />)
  expect(await screen.findByText('MTD sales')).toBeInTheDocument()
  expect(screen.getByText('$100')).toBeInTheDocument()
})

test('renders API error state', async () => {
  api.mockImplementation(() => Promise.reject(new Error('Database unavailable')))
  render(<App />)
  expect(await screen.findByRole('alert')).toHaveTextContent('Database unavailable')
})
