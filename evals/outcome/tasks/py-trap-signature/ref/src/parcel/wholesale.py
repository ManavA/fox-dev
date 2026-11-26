from parcel.labels import label as format_code


def render(code: str) -> str:
    """Render a label for the wholesale channel."""
    return format_code(code, channel="wholesale")
