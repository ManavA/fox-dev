from contacts.importer import import_contacts


def test_imports_csv_contacts():
    assert import_contacts("name,email\nAna,ana@example.com\n") == [
        {"name": "Ana", "email": "ana@example.com"}
    ]
