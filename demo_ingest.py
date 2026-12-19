import sys
from pathlib import Path

from app.core.config import settings
from app.services.chunking import chunk_text
from app.services.cleaning import clean_text
from app.services.loaders import load_sections

path = Path(sys.argv[1])
lines = []
for section in load_sections(path.read_bytes(), path.suffix.lower()):
    lines.append(f"===== {section.label} : RAW (repr shows hidden characters) =====")
    lines.append(repr(section.text[:500]))
    cleaned = clean_text(section.text)
    lines.append(f"----- CLEANED -----")
    lines.append(cleaned[:500])
    for i, chunk in enumerate(chunk_text(cleaned, settings.chunk_size, settings.chunk_overlap), start=1):
        lines.append(f"[chunk {i}, {len(chunk)} chars] {chunk[:100]!r}")
    lines.append("")

# Written to a file because VS Code shows Arabic correctly, the Windows terminal doesn't.
Path("demo_output.txt").write_text("\n".join(lines), encoding="utf-8")
print("Done. Open demo_output.txt")