import { BrowserRouter, Routes, Route, Link, Navigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import RouteErrorBoundary from './RouteErrorBoundary'
import InventoryList from './pages/InventoryList'
import CreateBooking from './pages/CreateBooking'

const queryClient = new QueryClient()

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <nav aria-label="Main navigation">
          <ul>
            <li><Link to="/inventory">Inventory</Link></li>
            <li><Link to="/booking">Book an Item</Link></li>
          </ul>
        </nav>
        <main id="main-content">
          <Routes>
            <Route path="/" element={<Navigate to="/inventory" replace />} />
            <Route
              path="/inventory"
              element={
                <RouteErrorBoundary>
                  <InventoryList />
                </RouteErrorBoundary>
              }
            />
            <Route
              path="/booking"
              element={
                <RouteErrorBoundary>
                  <CreateBooking />
                </RouteErrorBoundary>
              }
            />
          </Routes>
        </main>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
