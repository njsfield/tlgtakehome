from uuid import UUID


def encode_cursor(id: UUID) -> str:
    return str(id)


def decode_cursor(cursor: str) -> UUID:
    return UUID(cursor)
