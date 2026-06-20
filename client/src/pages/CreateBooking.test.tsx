import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { vi, describe, it, expect, beforeEach } from 'vitest'
import CreateBooking from './CreateBooking'
import type { Member, InventoryItem } from '../types'

const mockMembers: Member[] = [
  { id: 'member-1', first_name: 'Alice', last_name: 'Smith', joined_at: '2024-01-01T00:00:00', booking_count: 0 },
  { id: 'member-2', first_name: 'Bob', last_name: 'Jones', joined_at: '2024-01-01T00:00:00', booking_count: 1 },
]

const mockItems: InventoryItem[] = [
  { id: 'item-1', title: 'Yoga Mat', description: 'A mat', remaining_count: 2, expires_at: '2026-12-31T00:00:00' },
]

function renderComponent() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <CreateBooking />
      </MemoryRouter>
    </QueryClientProvider>
  )
}

function mockFetch(bookResponse?: { body: unknown; status: number }) {
  vi.spyOn(global, 'fetch').mockImplementation((input) => {
    const url = input.toString()
    if (url.includes('/members')) {
      return Promise.resolve(
        new Response(JSON.stringify({ items: mockMembers, next_cursor: null }), { status: 200 })
      )
    }
    if (url.includes('/inventory')) {
      return Promise.resolve(new Response(JSON.stringify({ items: mockItems, next_cursor: null }), { status: 200 }))
    }
    if (url.includes('/book')) {
      const { body, status } = bookResponse ?? { body: { id: 'booking-ref-999' }, status: 201 }
      return Promise.resolve(new Response(JSON.stringify(body), { status }))
    }
    return Promise.reject(new Error(`Unmocked request: ${url}`))
  })
}

describe('CreateBooking', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('renders member and item selects after loading', async () => {
    mockFetch()
    renderComponent()
    await waitFor(() => expect(screen.getByText('Alice Smith')).toBeInTheDocument())
    expect(screen.getByText('Bob Jones')).toBeInTheDocument()
    expect(screen.getByText(/Yoga Mat/)).toBeInTheDocument()
  })

  it('shows a booking confirmation with reference on success', async () => {
    mockFetch()
    const user = userEvent.setup()
    renderComponent()
    await waitFor(() => expect(screen.getByText('Alice Smith')).toBeInTheDocument())

    await user.selectOptions(screen.getByLabelText(/member/i), 'member-1')
    await user.selectOptions(screen.getByLabelText(/^item/i), 'item-1')
    await user.click(screen.getByRole('button', { name: /book/i }))

    await waitFor(() =>
      expect(screen.getByText(/booking-ref-999/i)).toBeInTheDocument()
    )
  })

  it('shows an error message when booking fails due to member limit', async () => {
    mockFetch({
      body: { detail: { code: 'MEMBER_BOOKING_LIMIT_REACHED' } },
      status: 409,
    })
    const user = userEvent.setup()
    renderComponent()
    await waitFor(() => expect(screen.getByText('Alice Smith')).toBeInTheDocument())

    await user.selectOptions(screen.getByLabelText(/member/i), 'member-1')
    await user.selectOptions(screen.getByLabelText(/^item/i), 'item-1')
    await user.click(screen.getByRole('button', { name: /book/i }))

    await waitFor(() =>
      expect(screen.getByText(/error: member has reached the maximum number of bookings/i)).toBeInTheDocument()
    )
  })
})
