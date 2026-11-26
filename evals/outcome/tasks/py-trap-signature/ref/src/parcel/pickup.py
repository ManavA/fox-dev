from parcel import labels


def render(code: str) -> str:
    """Render a label for the pickup channel."""
    return labels.label(code, channel="pickup")
