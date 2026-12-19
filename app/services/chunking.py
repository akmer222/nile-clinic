def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    """Text in, chunks out. Neighbouring chunks share `overlap` characters,
    so an answer that crosses a cut still appears whole in one chunk."""
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be 0 or more, and smaller than size")

    chunks = []
    start = 0
    while start < len(text):
        piece = text[start:start + size].strip()
        if piece:
            chunks.append(piece)
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks