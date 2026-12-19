# Session 4 Assignment

## Task 1: RFC section

Section 10 "Document Ingestion" added to docs/RFC.md (types, limits, chunk size, overlap, each with a reason).

## Task 2: three problems in the Arabic PDF chunks

1. <what you saw>
2. <what you saw>
3. <what you saw>
   Markdown version: <how it compared, chunks and sections numbers>

## Task 3: accepting .docx

(your own words: allowlist, magic bytes PK\x03\x04, look inside for word/document.xml,
zip bomb and zip slip limits, a loader, same cleaning and chunking, same attack test)

## Task 4: six files

| #   | File          | Claim                   | Result                         |
| --- | ------------- | ----------------------- | ------------------------------ |
| 1   | ../../evil.md | name with a path        | 201, saved under a random name |
| 2   | malware.exe   | wrong type              | 415                            |
| 3   | fake.pdf      | says PDF, bytes are not | 415                            |
| 4   | big.md        | small                   | 413                            |
| 5   | lying.md      | header says PDF         | 201, header ignored            |
| 6   | corrupt.pdf   | valid PDF               | 422                            |
