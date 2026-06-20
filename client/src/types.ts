export interface InventoryItem {
  id: string
  title: string
  description: string
  remaining_count: number
  expires_at: string
}

export interface Member {
  id: string
  first_name: string
  last_name: string
  joined_at: string
  booking_count: number
}

export interface InventoryPage {
  items: InventoryItem[]
  next_cursor: string | null
}

export interface MembersPage {
  items: Member[]
  next_cursor: string | null
}

export interface BookResponse {
  id: string
}

export interface ApiErrorDetail {
  code: string
}

export interface ApiError {
  detail: ApiErrorDetail
}
