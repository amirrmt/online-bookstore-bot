# Test results

Initial local tests: December 26, 2026 (PostgreSQL 18.4).

- Schema: 12 tables.
- Seed: 12 real bibliographic editions, 12 credited authors, 8 imprints, 12 catalog categories; fictional operational records.
- All 8 catalog queries passed, including searches, multiple authors and statistics.
- All 10 command handlers were tested with the SQL-backed adapter, including pagination and input validation.
- Python unit tests: 15 passed.
- Database constraints: all 10 invalid operations were rejected: mismatched customer/address, duplicate successful payment, duplicate shipment, negative stock, invalid ISBN, no book author, no book category, no order items, category cycle, bad status.
- Catalog role: SELECT permitted on catalog; write and private customer SELECT denied.
- Python compilation passed.

Package installation was blocked by a network/DNS error, so 4 webhook tests and 3 Psycopg integration tests were skipped. SQL tests used psql and a test query executor instead of Psycopg. These results cover local testing only, not the live deployment.
