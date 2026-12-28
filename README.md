# Online Bookstore Telegram Bot

A database course project. The bot lets Telegram users browse and search a bookstore catalog. It uses Python, Flask, pyTelegramBotAPI and PostgreSQL (Neon). The webhook runs on Vercel.

## Database

The schema follows the Phase 3 design and contains 12 tables:

`customer`, `customer_address`, `publisher`, `book`, `author`, `book_author`, `category`, `book_category`, `orders`, `order_item`, `payment`, `shipment`.

Table and column names use snake_case. IDs are BIGINT and prices are stored in Iranian rials. The schema checks ISBNs, statuses, postal codes, publication years and relationships between tables. Deferred constraints check required related rows at the end of each transaction.

The catalog has 12 books, 12 authors, 8 publisher imprints and 12 categories. Book metadata comes from publisher listings; prices, stock and transaction records are sample data. See [DATA_SOURCES.md](DATA_SOURCES.md).

## Commands

| Command | Description |
|---|---|
| `/start` | Welcome message |
| `/help` | List of commands |
| `/books [page]` | List books |
| `/book <id>` | Book details |
| `/search <text>` | Search by title, author or ISBN |
| `/authors [page]` | List authors |
| `/publishers [page]` | List publishers |
| `/categories [page]` | List categories |
| `/available [page]` | Books in stock |
| `/stats` | Catalog statistics |

Telegram sends updates to the Flask webhook, which calls the command handler. The handler queries PostgreSQL and sends the result back to Telegram.

## Setup

### BotFather

Open [@BotFather](https://t.me/BotFather) in Telegram and run /newbot. Set the display name to Online Bookstore, choose a username ending in bot, and keep the token private.

### Neon

Create a PostgreSQL project at [Neon](https://neon.com/). In the SQL Editor, run `sql/schema.sql`, then `sql/seed.sql` once on a fresh database.

Create a separate login role as the database owner:

```sql
CREATE ROLE bookstore_bot LOGIN;
```

Set a password privately (for example, using `\password bookstore_bot` in psql). Run `sql/permissions.sql` as the owner. Use a pooled connection URL for this role, not the database owner. The URL must use TLS.

Check the role's permissions:

```sql
SELECT has_table_privilege('bookstore_bot', 'book', 'SELECT') AS catalog_allowed,
       has_table_privilege('bookstore_bot', 'book', 'INSERT') AS write_allowed,
       has_table_privilege('bookstore_bot', 'customer', 'SELECT') AS customer_allowed;
```

Expected results: true, false, false. The role must not have inherited administrative or private-table access.

### Local setup

Python 3.12 is used. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Enter the BotFather token, Neon connection URL and generated webhook secret in `.env`. Leave WEBHOOK_URL empty until Vercel deployment. Do not commit `.env` or disclose its values.

To run Flask locally:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

Open http://127.0.0.1:5000/. It should return a JSON status of `ok`.

### GitHub

Create a public repository named online-bookstore-bot. For a new local repository:

```powershell
git init
git add .
git status --short
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/online-bookstore-bot.git
git push -u origin main
```

Check that credentials, the virtual environment and local database files are not tracked before pushing.

### Vercel

Import the GitHub repository at [Vercel](https://vercel.com/) and deploy the Flask app. Add these environment variables:

- BOT_TOKEN
- DATABASE_URL
- WEBHOOK_SECRET

Use the same values as in the local `.env`. Check that the production HTTPS address returns the health response without authentication.

### Webhook

Set WEBHOOK_URL in the local `.env` to the production URL with /webhook at the end. Run:

```powershell
.\.venv\Scripts\python.exe register_webhook.py
```

This sets the command list and registers the webhook with Telegram. Do not run polling at the same time. Try /start, /books, /book 1, /search Orwell and /stats.

## Tests

```powershell
python -m unittest discover -s tests -v
```

For webhook tests, install the dependencies first. The database integration tests need a separate test database populated with the schema and seed, and its restricted connection URL in TEST_DATABASE_URL. See [TEST_RESULTS.md](TEST_RESULTS.md) for the initial test results.

## Scope

The bot is read-only. It uses parameterized SQL, read-only transactions, a restricted database role and a webhook secret. It does not expose customer, address, order, payment or shipment records. Purchases and account management are not implemented.
