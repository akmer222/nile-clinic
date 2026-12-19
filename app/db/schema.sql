CREATE TABLE doctors (
    id        INTEGER PRIMARY KEY,
    name      TEXT NOT NULL,
    specialty TEXT NOT NULL,
    fee       INTEGER NOT NULL CHECK (fee > 0)
);

CREATE TABLE patients (
    id        INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL CHECK (length(trim(full_name)) >= 2),
    phone     TEXT NOT NULL CHECK (phone GLOB '01[0125][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]'),
    UNIQUE (phone, full_name)
);

CREATE TABLE slots (
    id        INTEGER PRIMARY KEY,
    doctor_id INTEGER NOT NULL REFERENCES doctors(id),
    starts_at TEXT NOT NULL,
    UNIQUE (doctor_id, starts_at)
);

CREATE TABLE appointments (
    id         INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    slot_id    INTEGER NOT NULL UNIQUE REFERENCES slots(id)
);