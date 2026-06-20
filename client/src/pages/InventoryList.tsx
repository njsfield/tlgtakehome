import { useInventory } from '../api/useInventory'

export default function InventoryList() {
  const { data, isLoading, isError } = useInventory()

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
