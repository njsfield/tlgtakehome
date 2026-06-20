import { useEffect, useState } from "react";
import type { Member, InventoryItem, BookResponse, ApiError } from "../types";
import { formatApiError } from "../types";

const API = "http://localhost:8000";

export default function CreateBooking() {
  const [members, setMembers] = useState<Member[]>([]);
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [memberId, setMemberId] = useState("");
  const [itemId, setItemId] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [confirmation, setConfirmation] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch(`${API}/members`).then((r) => r.json()),
      fetch(`${API}/inventory`).then(
        (r) => r.json() as Promise<{ items: InventoryItem[] }>,
      ),
    ])
      .then(([membersPage, inventoryPage]) => {
        setMembers(membersPage.items);
        setItems(inventoryPage.items);
      })
      .catch(() => setError("Failed to load form data"))
      .finally(() => setLoading(false));
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setConfirmation(null);
    setError(null);

    try {
      const res = await fetch(`${API}/book`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          member_id: memberId,
          inventory_item_id: itemId,
        }),
      });
      if (res.ok) {
        const data = (await res.json()) as BookResponse;
        setConfirmation(`Booking confirmed! Reference: ${data.id}`);
      } else {
        const data = (await res.json()) as ApiError;
        setError(formatApiError(data.detail.code));
      }
    } catch {
      setError("Network error — please try again");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) return <p>Loading...</p>;

  return (
    <>
      <h1>Book an Item</h1>
      {confirmation && <p role="status" aria-live="polite">{confirmation}</p>}
      <p
        id="booking-error"
        role="alert"
        aria-live="assertive"
        aria-atomic="true"
      >
        {error ?? ''}
      </p>
      <form onSubmit={handleSubmit} aria-describedby={error ? 'booking-error' : undefined}>
        <div>
          <label htmlFor="member">Member</label>
          <select
            id="member"
            value={memberId}
            onChange={(e) => setMemberId(e.target.value)}
            required
          >
            <option value="">Select a member</option>
            {members.map((m) => (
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
            {items.map((i) => (
              <option key={i.id} value={i.id}>
                {i.title} ({i.remaining_count} left)
              </option>
            ))}
          </select>
        </div>
        <button type="submit" disabled={submitting}>
          {submitting ? "Booking..." : "Book"}
        </button>
      </form>
    </>
  );
}
