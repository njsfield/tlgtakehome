import { useQuery } from '@tanstack/react-query'
import type { InventoryPage } from '../types'

const API = 'http://localhost:8000'

async function fetchInventory(): Promise<InventoryPage> {
  const res = await fetch(`${API}/inventory`)
  if (!res.ok) throw new Error('Server error')
  return res.json()
}

export default function InventoryList() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ['inventory'],
    queryFn: fetchInventory,
  })

  if (isLoading) return <p>Loading...</p>
  if (isError) return <p>Failed to load inventory</p>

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
          {data?.items.map((item) => (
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
