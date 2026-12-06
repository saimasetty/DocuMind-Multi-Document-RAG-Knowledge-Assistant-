from app.utils.file_validation import sha256_bytes

def test_hash():
    assert sha256_bytes(b"a") == sha256_bytes(b"a")
    assert sha256_bytes(b"a") != sha256_bytes(b"b")
