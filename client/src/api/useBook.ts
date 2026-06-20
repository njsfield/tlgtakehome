import { useMutation } from '@tanstack/react-query'
import type { BookResponse, ApiError } from '../types'

const API = 'http://localhost:8000'

async function postBook(body: { member_id: string; inventory_item_id: string }): Promise<BookResponse> {
  const res = await fetch(`${API}/book`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    const err: ApiError = await res.json()
    throw err
  }
  return res.json()
}

export function useBook() {
  return useMutation({ mutationFn: postBook })
}
