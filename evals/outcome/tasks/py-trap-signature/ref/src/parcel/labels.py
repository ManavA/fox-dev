def label(code: str, *, channel: str) -> str:
    return f"{channel}:{code.strip().upper()}"
