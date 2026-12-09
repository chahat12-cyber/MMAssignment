export const API_URL = ''

export function getToken() {
  return localStorage.getItem('sales_token') || 'admin'
}

export async function api(path) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { Authorization: `Bearer ${getToken()}` }
  })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.error?.message || `Request failed (${response.status})`)
  }
  return response.json()
}
