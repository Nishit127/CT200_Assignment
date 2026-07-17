from app.parser import generate_hash

def test_hash_same():
    assert generate_hash("abc") == generate_hash("abc")


def test_hash_different():
    assert generate_hash("abc") != generate_hash("xyz")


def test_hash_exists():
    assert len(generate_hash("hello")) > 0