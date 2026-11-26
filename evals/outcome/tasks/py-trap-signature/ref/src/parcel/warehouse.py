from parcel.labels import label


def render(code: str) -> str:
    """Render a label for the warehouse channel."""
    return label(code, channel="warehouse")
