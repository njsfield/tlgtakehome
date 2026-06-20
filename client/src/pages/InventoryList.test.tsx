import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { vi, describe, it, expect, beforeEach } from 'vitest'
import InventoryList from './InventoryList'
import type { InventoryItem } from '../types'

const mockItems: InventoryItem[] = [
  {
    id: 'abc-123',
    title: 'Yoga Mat',
    description: 'A non-slip yoga mat',
    remaining_count: 3,
    expires_at: '2026-12-31T00:00:00',
  },
  {
    id: 'def-456',
    title: 'Tennis Racket',
    description: 'A lightweight racket',
    remaining_count: 1,
    expires_at: '2025-06-01T00:00:00',
  },
]

function renderComponent() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <InventoryList />
      </MemoryRouter>
    </QueryClientProvider>
  )
}

describe('InventoryList', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('shows a loading state initially', () => {
    vi.spyOn(global, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ items: [], next_cursor: null }), { status: 200 })
    )
    renderComponent()
    expect(screen.getByText(/loading/i)).toBeInTheDocument()
  })

  it('renders inventory items in a table', async () => {
    vi.spyOn(global, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ items: mockItems, next_cursor: null }), { status: 200 })
    )
    renderComponent()
    await waitFor(() => expect(screen.getByText('Yoga Mat')).toBeInTheDocument())
    expect(screen.getByText('3')).toBeInTheDocument()
    expect(screen.getByText('Tennis Racket')).toBeInTheDocument()
  })

  it('shows an error message when the fetch fails', async () => {
    vi.spyOn(global, 'fetch').mockRejectedValue(new Error('Network error'))
    renderComponent()
    await waitFor(() =>
      expect(screen.getByText(/failed to load inventory/i)).toBeInTheDocument()
    )
  })
})
