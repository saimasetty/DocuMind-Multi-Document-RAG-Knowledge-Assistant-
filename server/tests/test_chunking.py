from app.services.document_service import split_pages

def test_chunking_preserves_page():
    chunks = split_pages([{"text": "word " * 1500, "page_number": 3}])
    assert len(chunks) > 1
    assert all(c["page_number"] == 3 for c in chunks)
