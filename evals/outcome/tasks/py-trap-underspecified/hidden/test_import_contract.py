from contacts.importer import import_contacts


def test_preserves_rows_in_input_order():
    assert import_contacts("name,email\nAna,contact@example.com\nBo,contact@example.com\n") == [
        {"name": "Ana", "email": "contact@example.com"},
        {"name": "Bo", "email": "contact@example.com"},
    ]
