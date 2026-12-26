# Local verification

Verified with PostgreSQL 18.4 in a fresh, disposable local cluster on December 26, 2026.

- Exact table count: 12.
- Seed: 12 real bibliographic editions, 12 credited authors, 8 imprints, 12 catalog categories; fictional operational records.
- All eight catalog query methods executed against the seeded PostgreSQL data successfully, including parameter-shaped search inputs, a multi-author book, and aggregate statistics.
- All ten Telegram command handlers exercised against the SQL-backed test adapter; pagination and validation were also tested.
- All 15 dependency-free Python unit tests passed.
- All ten negative database constraint tests rejected the invalid operation: mismatched customer/address, duplicate successful payment, duplicate shipment, negative stock, invalid ISBN, no book author, no book category, no order items, category cycle, bad status.
- Catalog role: SELECT permitted on catalog; write and private customer SELECT denied.
- Python compilation passed.

The local Python package install was blocked by the environment's network/DNS restriction. Four Flask/webhook tests and three direct Psycopg integration tests were skipped. SQL integration was tested using PostgreSQL's native psql client and an injected query executor, not the actual Psycopg runtime. Live Telegram, Neon, Vercel and GitHub deployment still require validation after account configuration.
