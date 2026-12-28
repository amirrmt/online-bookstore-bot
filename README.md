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

## Scope

The bot is read-only. It uses parameterized SQL, read-only transactions, a restricted database role and a webhook secret. It does not expose customer, address, order, payment or shipment records. Purchases and account management are not implemented.
