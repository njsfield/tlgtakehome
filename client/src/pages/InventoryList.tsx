import { useEffect } from 'react'
import { useInventory } from '../api/useInventory'

export default function InventoryList() {
  useEffect(() => { document.title = 'Available Inventory — Ten' }, [])

  const { data, isLoading, isError } = useInventory()

  if (isLoading) return <p role="status" aria-live="polite">Loading...</p>
  if (isError) return <p role="alert">Failed to load inventory</p>

  return (
    <>
      <h1>Available Inventory</h1>
      <table>
        <caption className="sr-only">Available inventory items</caption>
        <thead>
          <tr>
            <th scope="col">Title</th>
            <th scope="col">Description</th>
            <th scope="col">Remaining</th>
            <th scope="col">Expires</th>
          </tr>
        </thead>
        <tbody>
          {data?.items.map((item) => (
            <tr key={item.id}>
              <td>{item.title}</td>
              <td>{item.description}</td>
              <td>
                <span aria-label={`${item.remaining_count} remaining`}>
                  {item.remaining_count}
                </span>
              </td>
              <td>{new Date(item.expires_at).toLocaleDateString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  )
}
