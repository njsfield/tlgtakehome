import { useQuery } from '@tanstack/react-query'
import type { MembersPage } from '../types'
import { queryKeys } from './keys'

const API = 'http://localhost:8000'

async function fetchMembers(): Promise<MembersPage> {
  const res = await fetch(`${API}/members`)
  if (!res.ok) throw new Error('Server error')
  return res.json()
}

export function useMembers() {
  return useQuery({
    queryKey: queryKeys.members,
    queryFn: fetchMembers,
  })
}
