import sys

from fastapi.testclient import TestClient

from app.api.server import app
from app.core.config import settings

sys.stdout.reconfigure(encoding="utf-8")


def show(label, response):
    print(f"{label}: {response.status_code} {response.json()}")


good = {"doctor_id": 1, "date": "2026-12-17", "time": "18:30", "patient_name": "Ahmed Ali", "phone": "01012345678"}

with TestClient(app, raise_server_exceptions=False) as client:
    print("--- Session 3: the contract ---")
    show("health (expect 200)", client.get("/health"))
    show("doctors (expect 200)", client.get("/doctors"))
    show("chat empty (expect 422)", client.post("/chat", json={"message": ""}))
    show("book ok (expect 201)", client.post("/appointments", json=good))
    show("book same slot (expect 409)", client.post("/appointments", json=good))
    show("unknown doctor (expect 404)", client.post("/appointments", json={**good, "doctor_id": 99}))
    show("bad time (expect 422)", client.post("/appointments", json={**good, "time": "abc"}))
    show("Wednesday (expect 409)", client.post("/appointments", json={**good, "date": "2026-12-16"}))
    show("unknown url (expect 404)", client.get("/nope"))
    show("phone 0101234 (expect 422 after your Session 3 fix)", client.post("/appointments", json={**good, "time": "19:30", "phone": "0101234"}))

    print("\n--- Session 4: six strangers at the upload door ---")

    def upload(label, name, content, content_type="application/octet-stream"):
        show(label, client.post("/documents", files={"file": (name, content, content_type)}))

    upload("1 path in the name (expect 201)", "../../evil.md", b"# Prices\nInternal medicine: 450 EGP\n", "text/markdown")
    upload("2 .exe (expect 415)", "malware.exe", b"MZ\x90\x00", "application/x-msdownload")
    upload("3 fake pdf (expect 415)", "fake.pdf", b"MZ\x90\x00 this is not a pdf")
    upload("4 too big (expect 413)", "big.md", b"a" * (settings.max_upload_bytes + 10), "text/markdown")
    upload("5 lying Content-Type (expect 201)", "lying.md", b"# Hours\nSunday 5 PM", "application/pdf")
    upload("6 corrupt pdf (expect 422)", "corrupt.pdf", b"%PDF-1.4\nthis is not really a pdf", "application/pdf")

print("\nFiles on disk:", sorted(p.name for p in settings.upload_dir.iterdir()))