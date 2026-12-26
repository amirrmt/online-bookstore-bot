# Online Bookstore Telegram Bot

A university database course demonstration. A public, read-only Telegram catalog backed by PostgreSQL on Neon and a Flask webhook on Vercel, using pyTelegramBotAPI and Psycopg.

## Database design

Based on the supplied six-page Phase 3 design. Exactly twelve entities are mapped to lower snake_case PostgreSQL names:

| Phase 3 | SQL table |
|---|---|
| Customer | customer |
| CustomerAddress | customer_address |
| Publisher | publisher |
| Book | book |
| Author | author |
| BookAuthor | book_author |
| Category | category |
| BookCategory | book_category |
| Orders | orders |
| OrderItem | order_item |
| Payment | payment |
| Shipment | shipment |

The schema preserves all documented attributes, data types, key relationships, composite keys, conditional columns and cardinalities. Identity generation is used for BIGINT entity IDs; money uses NUMERIC(18,0) in Iranian rials. Where the source only marked a CHECK without defining allowed values, the approved demo implementation uses English statuses, ten-digit postal codes, ISBN checksum validation and positive publication years. The category self-reference rejects cycles. Deferred constraint triggers check the one-or-more links at transaction commit.

The PostgreSQL seed contains 12 real book editions, 12 credited authors, eight publisher imprints, 12 example categories and fictional operational records, with a multiple-author book and both available and out-of-stock items. See [DATA_SOURCES.md](DATA_SOURCES.md).

## Architecture

```text
Telegram user → Telegram Bot API → Vercel Flask /webhook
    → synchronous pyTelegramBotAPI handler → parameterized SQL
    → Neon PostgreSQL → formatted Telegram message
```

| Command | Description |
|---|---|
| /start | Welcome |
| /help | Command reference |
| /books [page] | ID, title, author, price, quantity |
| /book <id> | Full bibliographic and inventory information |
| /search <text> | Title, author or ISBN search |
| /authors [page] | Authors with active book counts |
| /publishers [page] | Publishers with active book counts |
| /categories [page] | Categories, parent and book counts |
| /available [page] | In-stock titles |
| /stats | Catalog counts and stock summary |

## Deployment, step by step

### 1. BotFather

In the Telegram client open [@BotFather](https://t.me/BotFather), enter /newbot, use display name **Online Bookstore** and choose an available username ending in bot. Copy the token privately; it is a credential. Do not commit it, share a screenshot of it, or send it in chat.

### 2. Neon

Create a free project named online-bookstore at [Neon](https://neon.com/). Choose PostgreSQL and a suitable nearby region, then open its SQL Editor with the database owner's role.

Run the complete contents of sql/schema.sql once, then sql/seed.sql once, each against the same fresh database. These scripts create and populate data; the deployed bot itself is strictly read-only.

Create an ordinary PostgreSQL role, not a Neon superuser role and not an owner. In an owner SQL session:

```sql
CREATE ROLE bookstore_bot LOGIN;
```

Set a strong random password securely using an authorized PostgreSQL client (psql's interactive `\password bookstore_bot` is suitable). Alternatively create the role and set its password in a private SQL session; do not save credentials in a tracked file. Run sql/permissions.sql as owner. Check that the ordinary role has no administrative role memberships or inherited private-table access.

Obtain a pooled Neon connection URL for that role (host containing -pooler, TLS enabled), with database and username matching the project. Set DATABASE_URL to that URL. Do not use the project owner's URL in Vercel. The restricted role can SELECT only the six catalog tables, never customer, address, order, payment or shipment data.

To confirm the role:

```sql
SELECT has_table_privilege('bookstore_bot', 'book', 'SELECT') AS catalog_allowed,
       has_table_privilege('bookstore_bot', 'book', 'INSERT') AS write_allowed,
       has_table_privilege('bookstore_bot', 'customer', 'SELECT') AS customer_allowed;
```

Expected: true, false, false.

### 3. Local environment

Use Python 3.12. On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in the local .env privately. Create a webhook secret using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Set BOT_TOKEN, DATABASE_URL and WEBHOOK_SECRET; leave WEBHOOK_URL empty until the deployment URL is known. The same three secret values must be configured in Vercel, never uploaded to GitHub. Start the development server and test the health endpoint:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

Visit http://127.0.0.1:5000/; expected JSON: {"service":"Online Bookstore","status":"ok"}.

### 4. GitHub public repository

Create a new public repository named online-bookstore-bot. Upload only source files and documentation. Verify .env is ignored before pushing:

```powershell
git init
git add .
git status --short
git commit -m "Implement read-only Online Bookstore Telegram bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/online-bookstore-bot.git
git push -u origin main
```

Do not upload the supplied course PDF, credentials, local PostgreSQL test files or virtual environment.

### 5. Vercel

Sign up with GitHub at [Vercel](https://vercel.com/). Import the repository, select Flask if needed (Vercel auto-detects the root app.py and Flask dependency), configure the following production environment variables, and deploy:

- BOT_TOKEN: BotFather token
- DATABASE_URL: restricted role's pooled Neon URL
- WEBHOOK_SECRET: generated token

Choose the production HTTPS domain, not an authenticated preview domain. The root path must return the health response without authentication.

### 6. Register webhook

Update the local .env WEBHOOK_URL value to https://YOUR-DEPLOYMENT.vercel.app/webhook, with the same webhook secret as Vercel. Run:

```powershell
.\.venv\Scripts\python.exe register_webhook.py
```

This registers all ten BotFather menu commands via Telegram's Bot API, sets the HTTPS webhook with a secret token, and verifies the returned URL. Do not run polling concurrently with the webhook. Send /start, /books, /book 1, /search Orwell and /stats in Telegram.

## Testing

```powershell
python -m unittest discover -s tests -v
```

Command tests run without third-party dependencies. Flask webhook tests run when the dependencies are installed. For a live PostgreSQL test, provision a disposable database with schema.sql and seed.sql, set TEST_DATABASE_URL to its restricted role URL, and run tests again. Never point destructive schema tests at a real production database.

## Safety and limitations

- Read-only transactions, static SQL and bound input parameters.
- An ordinary database role limited to catalog SELECT statements.
- Webhook authentication through Telegram's secret-token header.
- Public bot exposes only book catalog information. It does not retrieve accounts, addresses, orders, payments or shipments.
- No purchases, customer authentication, messaging beyond command replies, or changes to the database.
- All book prices, inventory counts and other business transactions are fictional demo data.
- For a production commercial service, add stronger rate limits, monitoring and a real inventory data source.
