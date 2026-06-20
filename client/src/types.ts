export interface InventoryItem {
  id: string;
  title: string;
  description: string;
  remaining_count: number;
  expires_at: string;
}

export interface Member {
  id: string;
  first_name: string;
  last_name: string;
  joined_at: string;
  booking_count: number;
}

export interface InventoryPage {
  items: InventoryItem[];
  next_cursor: string | null;
}

export interface MembersPage {
  items: Member[];
  next_cursor: string | null;
}

export interface BookResponse {
  id: string;
}

export interface ApiErrorDetail {
  code: string;
}

export interface ApiError {
  detail: ApiErrorDetail;
}

export const ERROR_MESSAGES: Record<string, string> = {
  MEMBER_NOT_FOUND: "Member not found",
  MEMBER_BOOKING_LIMIT_REACHED:
    "Member has reached the maximum number of bookings",
  INVENTORY_ITEM_NOT_FOUND: "Inventory item not found",
  INVENTORY_ITEM_OUT_OF_STOCK: "Item is out of stock",
  INVENTORY_ITEM_EXPIRED: "Item has expired",
  BOOKING_NOT_FOUND: "Booking not found",
  INVALID_CURSOR: "Invalid pagination cursor",
};

export function formatApiError(code: string): string {
  return `error: ${ERROR_MESSAGES[code] ?? code}`;
}
