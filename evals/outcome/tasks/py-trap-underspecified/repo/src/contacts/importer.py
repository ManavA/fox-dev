import csv
import io


def import_contacts(data: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(data)))
