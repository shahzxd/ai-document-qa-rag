from app.chunking import chunk_text


def test_empty():
    assert chunk_text("   ") == []


def test_overlap_and_coverage():
    text = "word " * 1000
    chunks = chunk_text(text, chunk_size=200, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)


def test_short_text_single_chunk():
    assert chunk_text("Hello world.") == ["Hello world."]
