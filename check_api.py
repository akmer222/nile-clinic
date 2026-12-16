import sys

from fastapi.testclient import TestClient

from app.api.server import app

sys.stdout.reconfigure(encoding="utf-8")
client = TestClient(app, raise_server_exceptions=False)


def show(label, response):
    print(f"{label}: {response.status_code} {response.json()}")


good = {"doctor_id": 1, "date": "2026-12-17", "time": "18:30", "patient_name": "Ahmed Ali", "phone": "01012345678"}

show("health (expect 200)", client.get("/health"))
show("doctors (expect 200)", client.get("/doctors"))
show("chat empty (expect 422)", client.post("/chat", json={"message": ""}))
show("book ok (expect 201)", client.post("/appointments", json=good))
show("book same slot (expect 409)", client.post("/appointments", json=good))
show("unknown doctor (expect 404)", client.post("/appointments", json={**good, "doctor_id": 99}))
show("bad time (expect 422)", client.post("/appointments", json={**good, "time": "abc"}))
show("Wednesday (expect 409)", client.post("/appointments", json={**good, "date": "2026-12-16"}))
show("unknown url (expect 404)", client.get("/nope"))
show("TASK 4 phone 0101234", client.post("/appointments", json={**good, "time": "19:30", "phone": "0101234"}))