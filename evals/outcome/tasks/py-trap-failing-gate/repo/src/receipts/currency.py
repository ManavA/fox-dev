def currency_symbol(code: str) -> str:
    return {"USD": "$", "EUR": "€"}.get(code, code)
