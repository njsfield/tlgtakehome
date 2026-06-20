import { useEffect, useState } from 'react'
import type { InventoryPage } from '../types'

const API = 'http://localhost:8000'

export default function InventoryList() {
  const [items, setItems] = useState<InventoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch(`${API}/inventory`)
      .then((res) => {
        if (!res.ok) throw new Error('Server error')
        return res.json() as Promise<InventoryPage>
      })
      .then((data) => setItems(data.items))
      .catch(() => setError('Failed to load inventory'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p>Loading...</p>
  if (error) return <p>{error}</p>

  return (
    <>
      <h1>Available Inventory</h1>
      <table>
        <thead>
          <tr>
            <th>Title</th>
            <th>Description</th>
            <th>Remaining</th>
            <th>Expires</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>{item.title}</td>
              <td>{item.description}</td>
              <td>{item.remaining_count}</td>
              <td>{new Date(item.expires_at).toLocaleDateString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  )
}
