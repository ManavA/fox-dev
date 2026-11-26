from parcel import labels


def render(code: str) -> str:
    """Render a label for the returns channel."""
    return labels.label(code, channel="returns")
