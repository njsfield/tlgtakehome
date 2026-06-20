import { useQuery } from '@tanstack/react-query'
import type { InventoryPage } from '../types'
import { queryKeys } from './keys'

const API = 'http://localhost:8000'

async function fetchInventory(): Promise<InventoryPage> {
  const res = await fetch(`${API}/inventory`)
  if (!res.ok) throw new Error('Server error')
  return res.json()
}

export function useInventory() {
  return useQuery({
    queryKey: queryKeys.inventory,
    queryFn: fetchInventory,
  })
}
