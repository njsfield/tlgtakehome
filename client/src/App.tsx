import { BrowserRouter, Routes, Route, Link, Navigate } from 'react-router-dom'
import InventoryList from './pages/InventoryList'
import CreateBooking from './pages/CreateBooking'

export default function App() {
  return (
    <BrowserRouter>
      <nav>
        <Link to="/inventory">Inventory</Link>
        {' | '}
        <Link to="/booking">Book an Item</Link>
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/inventory" replace />} />
          <Route path="/inventory" element={<InventoryList />} />
          <Route path="/booking" element={<CreateBooking />} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}
