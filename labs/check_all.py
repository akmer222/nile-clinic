"""Checks every promise the API makes, with ONE command:

    uv run python labs/check_all.py

Needs PostgreSQL running (docker compose up -d). It EMPTIES the appointments and patients tables first.
Exit code 0 = every promise kept, 1 = at least one broken (that's what a CI pipeline would look at).
"""
import asyncio
import datetime as dt
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so "import app" works from the labs folder
sys.stdout.reconfigure(encoding="utf-8")

import httpx  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.api.server import app  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.db.session import engine  # noqa: E402

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
results: list[tuple[bool, str]] = []
state: dict = {}


def promise(ok: bool, name: str, detail: str = "") -> None:
    results.append((ok, name))
    print(f"{'PASS' if ok else 'FAIL'}  {len(results):>2}. {name}" + (f"   [{detail}]" if detail else ""))


def one_error_shape(response: httpx.Response) -> bool:
    body = response.json()
    return set(body) == {"error"} and {"code", "message"} <= set(body["error"])


# ---------------------------------------------------------------- helpers
def service_days(doctor: dict, count: int) -> list[dt.date]:
    """The next `count` days (starting tomorrow) on which this doctor works."""
    days, day = [], dt.date.today() + dt.timedelta(days=1)
    while len(days) < count:
        if WEEKDAYS[day.weekday()] in doctor["days"]:
            days.append(day)
        day += dt.timedelta(days=1)
    return days


def slot_at(doctor: dict, day: dt.date, k: int) -> dict:
    """The k-th 30-minute slot of the doctor's day, as the JSON the API expects."""
    start = dt.datetime.combine(day, dt.time.fromisoformat(doctor["start"]))
    return {"date": day.isoformat(), "time": (start + dt.timedelta(minutes=30 * k)).strftime("%H:%M")}


def patient(i: int) -> dict:
    return {"patient_name": f"Patient {i:02d}", "phone": f"010{i:08d}"}


async def book(c: httpx.AsyncClient, slot: dict, i: int, key: str | None = None) -> httpx.Response:
    headers = {"Idempotency-Key": key} if key else {}
    return await c.post("/appointments", json={"doctor_id": 1, **slot, **patient(i)}, headers=headers)


def reset_data() -> None:
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE appointments, patients RESTART IDENTITY CASCADE"))


def times(appointments: list[dict]) -> list[str]:
    return [f"{a['date']} {a['time'][:5]}" for a in appointments]


# ---------------------------------------------------------------- the promises
async def run_promises(c: httpx.AsyncClient) -> None:
    # --- the basics -----------------------------------------------------------
    r = await c.get("/health")
    promise(r.status_code == 200, "GET /health answers 200")

    r = await c.get("/doctors")
    doctors = r.json()
    promise(r.status_code == 200 and len(doctors) == 2, "GET /doctors lists both doctors")
    adel = doctors[0]
    day1, day2 = service_days(adel, 2)

    r = await c.post("/appointments", json={"doctor_id": 1, **slot_at(adel, day1, 7), "patient_name": "Ahmed Ali", "phone": "0101234"})
    promise(r.status_code == 422 and one_error_shape(r), "a phone number with 7 digits is refused with 422, in the one error shape",
            f"got {r.status_code}")

    r = await c.post("/appointments", json={"doctor_id": 99, **slot_at(adel, day1, 0), **patient(90)})
    promise(r.status_code == 404 and one_error_shape(r), "an unknown doctor gives 404, in the one error shape", f"got {r.status_code}")

    # --- the upload door: six strangers ---------------------------------------
    async def upload(name: str, content: bytes, content_type: str = "application/octet-stream") -> httpx.Response:
        return await c.post("/documents", files={"file": (name, content, content_type)})

    r = await upload("../../evil.md", b"# Prices\nInternal medicine: 450 EGP\n", "text/markdown")
    promise(r.status_code == 201 and "evil" not in str(r.json().get("document_id")), "upload: a name with ../ is accepted but never used on disk")
    r = await upload("malware.exe", b"MZ\x90\x00", "application/x-msdownload")
    promise(r.status_code == 415, "upload: .exe is refused with 415", f"got {r.status_code}")
    r = await upload("fake.pdf", b"MZ\x90\x00 this is not a pdf")
    promise(r.status_code == 415, "upload: a fake PDF (wrong first bytes) is refused with 415", f"got {r.status_code}")
    r = await upload("big.md", b"a" * (settings.max_upload_bytes + 10), "text/markdown")
    promise(r.status_code == 413, "upload: a file over the size limit is refused with 413", f"got {r.status_code}")
    r = await upload("lying.md", b"# Hours\nSunday 5 PM", "application/pdf")
    promise(r.status_code == 201, "upload: a lying Content-Type header is ignored", f"got {r.status_code}")
    r = await upload("corrupt.pdf", b"%PDF-1.4\nthis is not really a pdf", "application/pdf")
    promise(r.status_code == 422, "upload: a corrupt PDF is refused with 422", f"got {r.status_code}")

    # --- safe booking ---------------------------------------------------------
    r = await book(c, slot_at(adel, day1, 0), 1)
    state["first"] = r.json()
    promise(r.status_code == 201, "booking a free slot returns 201", f"got {r.status_code}")

    rs = await asyncio.gather(*[book(c, slot_at(adel, day1, 1), i) for i in range(20)])
    got = dict(Counter(r.status_code for r in rs))
    promise(got == {201: 1, 409: 19}, "20 patients, same slot, same moment: exactly 1 x 201 and 19 x 409", f"got {got}")

    a = await book(c, slot_at(adel, day1, 2), 50, key="ticket-retry-001")
    b = await book(c, slot_at(adel, day1, 2), 50, key="ticket-retry-001")
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT count(*) FROM appointments WHERE idempotency_key = 'ticket-retry-001'")).scalar()
    promise(a.status_code == b.status_code == 201 and a.json()["id"] == b.json()["id"] and rows == 1,
            "a retry with the same Idempotency-Key returns the same booking, never a second one", f"{rows} row(s)")

    rs = await asyncio.gather(*[book(c, slot_at(adel, day1, 3), 60, key="ticket-burst-001") for _ in range(5)])
    ids = {r.json().get("id") for r in rs}
    got = dict(Counter(r.status_code for r in rs))
    promise(set(got) == {201} and len(ids) == 1, "5 identical retries at the same moment all get the same booking", f"got {got}, ids {ids}")

    # --- moving appointments --------------------------------------------------
    r = await book(c, slot_at(adel, day1, 4), 70)
    moving_id = r.json()["id"]
    r = await c.put(f"/appointments/{moving_id}", json=slot_at(adel, day1, 5))
    promise(r.status_code == 200 and r.json()["time"][:5] == slot_at(adel, day1, 5)["time"],
            "reschedule to a free slot returns 200 with the new time", f"got {r.status_code}")

    r1 = await c.put(f"/appointments/{moving_id}", json=slot_at(adel, day1, 5))
    r2 = await c.put(f"/appointments/{moving_id}", json=slot_at(adel, day1, 5))
    promise(r1.status_code == r2.status_code == 200 and r1.json() == r2.json(),
            "moving to the slot it is already in, twice, is safe without any key")

    r = await c.put(f"/appointments/{moving_id}", json=slot_at(adel, day1, 1))  # slot 1 was won by someone else
    after = (await c.get(f"/appointments/{moving_id}")).json()
    promise(r.status_code == 409 and one_error_shape(r) and after["time"][:5] == slot_at(adel, day1, 5)["time"],
            "moving into a taken slot returns 409 and leaves the appointment where it was", f"got {r.status_code}")

    ids = []
    for k, i in ((0, 80), (1, 81), (2, 82)):
        ids.append((await book(c, slot_at(adel, day2, k), i)).json()["id"])
    before = times([(await c.get(f"/appointments/{i}")).json() for i in ids])

    bad = {"moves": [
        {"appointment_id": ids[0], **slot_at(adel, day2, 4)},
        {"appointment_id": ids[1], **slot_at(adel, day2, 5)},
        {"appointment_id": ids[2], **slot_at(adel, day1, 0)},  # taken by the very first booking
    ]}
    r = await c.post("/appointments/rush-move", json=bad)
    after = times([(await c.get(f"/appointments/{i}")).json() for i in ids])
    promise(r.status_code == 409 and after == before, "rush-move is all or nothing: one bad move cancels all three",
            f"got {r.status_code}; unchanged={after == before}")

    good = {"moves": [{"appointment_id": ids[n], **slot_at(adel, day2, k)} for n, k in enumerate((4, 5, 6))]}
    r = await c.post("/appointments/rush-move", json=good)
    expected = times([slot_at(adel, day2, k) for k in (4, 5, 6)])
    promise(r.status_code == 200 and times(r.json()) == expected, "rush-move with free targets moves all three", f"got {r.status_code}")


async def main() -> int:
    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with app.router.lifespan_context(app):  # startup: tables, doctors, slots
        reset_data()
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            await run_promises(c)

    async with app.router.lifespan_context(app):  # a brand-new start of the app: did the data survive?
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
            r = await c.get(f"/appointments/{state['first']['id']}")
            promise(r.status_code == 200 and r.json() == state["first"], "a booking survives a restart of the app")

    kept = sum(ok for ok, _ in results)
    print(f"\n{kept}/{len(results)} promises kept")
    for ok, name in results:
        if not ok:
            print(f"BROKEN: {name}")
    return 0 if kept == len(results) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
