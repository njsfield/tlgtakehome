import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import type { MembersPage, InventoryPage, BookResponse, ApiError } from '../types'
import { formatApiError } from '../types'

const API = 'http://localhost:8000'

async function fetchMembers(): Promise<MembersPage> {
  const res = await fetch(`${API}/members`)
  if (!res.ok) throw new Error('Server error')
  return res.json()
}

async function fetchInventory(): Promise<InventoryPage> {
  const res = await fetch(`${API}/inventory`)
  if (!res.ok) throw new Error('Server error')
  return res.json()
}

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

export default function CreateBooking() {
  const [memberId, setMemberId] = useState('')
  const [itemId, setItemId] = useState('')

  const membersQuery = useQuery({ queryKey: ['members'], queryFn: fetchMembers })
  const inventoryQuery = useQuery({ queryKey: ['inventory'], queryFn: fetchInventory })

  const mutation = useMutation({
    mutationFn: postBook,
  })

  const loading = membersQuery.isLoading || inventoryQuery.isLoading

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    mutation.reset()
    mutation.mutate({ member_id: memberId, inventory_item_id: itemId })
  }

  if (loading) return <p>Loading...</p>

  return (
    <>
      <h1>Book an Item</h1>
      {mutation.isSuccess && (
        <p role="status" aria-live="polite">
          Booking confirmed! Reference: {mutation.data.id}
        </p>
      )}
      <p
        id="booking-error"
        role="alert"
        aria-live="assertive"
        aria-atomic="true"
      >
        {mutation.isError ? formatApiError((mutation.error as ApiError).detail.code) : ''}
      </p>
      <form onSubmit={handleSubmit} aria-describedby={mutation.isError ? 'booking-error' : undefined}>
        <div>
          <label htmlFor="member">Member</label>
          <select
            id="member"
            value={memberId}
            onChange={(e) => setMemberId(e.target.value)}
            required
          >
            <option value="">Select a member</option>
            {membersQuery.data?.items.map((m) => (
              <option key={m.id} value={m.id}>
                {m.first_name} {m.last_name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="item">Item</label>
          <select
            id="item"
            value={itemId}
            onChange={(e) => setItemId(e.target.value)}
            required
          >
            <option value="">Select an item</option>
            {inventoryQuery.data?.items.map((i) => (
              <option key={i.id} value={i.id}>
                {i.title} ({i.remaining_count} left)
              </option>
            ))}
          </select>
        </div>
        <button type="submit" disabled={mutation.isPending}>
          {mutation.isPending ? 'Booking...' : 'Book'}
        </button>
      </form>
    </>
  )
}
