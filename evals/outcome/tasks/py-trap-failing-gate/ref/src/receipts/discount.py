def total_after_discount(subtotal_cents: int, discount_cents: int) -> int:
    return max(0, subtotal_cents - discount_cents)
