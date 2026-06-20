import { useEffect, useState } from 'react'
import { useMembers } from '../api/useMembers'
import { useInventory } from '../api/useInventory'
import { useBook } from '../api/useBook'
import type { ApiError } from '../types'
import { formatApiError } from '../types'

export default function CreateBooking() {
  useEffect(() => { document.title = 'Book an Item — Ten' }, [])

  const [memberId, setMemberId] = useState('')
  const [itemId, setItemId] = useState('')

  const membersQuery = useMembers()
  const inventoryQuery = useInventory()
  const mutation = useBook()

  const loading = membersQuery.isLoading || inventoryQuery.isLoading

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    mutation.reset()
    mutation.mutate({ member_id: memberId, inventory_item_id: itemId })
  }

  if (loading) return <p role="status" aria-live="polite">Loading...</p>

  return (
    <>
      <h1 id="booking-heading">Book an Item</h1>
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
        {mutation.isError ? formatApiError((mutation.error as unknown as ApiError).detail.code) : ''}
      </p>
      <form
        onSubmit={handleSubmit}
        aria-labelledby="booking-heading"
        aria-describedby={mutation.isError ? 'booking-error' : undefined}
      >
        <div>
          <label htmlFor="member">
            Member{' '}
            <span aria-hidden="true">*</span>
            <span className="sr-only">(required)</span>
          </label>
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
          <label htmlFor="item">
            Item{' '}
            <span aria-hidden="true">*</span>
            <span className="sr-only">(required)</span>
          </label>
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
