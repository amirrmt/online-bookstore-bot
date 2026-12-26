"""Telegram command parsing, validation, formatting, and synchronous delivery."""
from database import PAGE_SIZE, Catalog

COMMANDS = [
    ("start", "Welcome to Online Bookstore"),
    ("help", "See all commands"),
    ("books", "Browse books (optional page number)"),
    ("book", "View one book by ID"),
    ("search", "Find books by title, author or ISBN"),
    ("authors", "List authors (optional page number)"),
    ("publishers", "List publishers (optional page number)"),
    ("categories", "Browse categories (optional page number)"),
    ("available", "Books in stock (optional page number)"),
    ("stats", "Catalog statistics"),
]

HELP = """Online Bookstore — commands
/books [page] — Browse books
/book <id> — Show a book's details
/search <title, author or ISBN> — Find books
/authors [page] — Browse authors
/publishers [page] — Browse publishers
/categories [page] — Browse categories
/available [page] — List books in stock
/stats — Show catalog statistics
/help — Show this list

Examples: /book 1, /search Orwell, /books 2
All prices and stock counts are demonstration data."""


def money(value):
    return f"{int(value):,} IRR"


def short(value, length=100):
    text = str(value or "").replace("\n", " ").replace("\r", " ").strip()
    return text if len(text) <= length else text[:length - 1] + "…"


def integer(argument, maximum):
    if not argument or not argument.isascii() or not argument.isdigit() or len(argument) > 19:
        raise ValueError("Invalid integer")
    val = int(argument)
    if not 1 <= val <= maximum:
        raise ValueError("Out of range")
    return val


def page_number(argument):
    return integer(argument, 1000) if argument else 1


def book_summary(book):
    stock = f"{book['available_quantity']} in stock" if book['available_quantity'] else "Out of stock"
    return (f"#{book['book_id']} — {short(book['title'], 120)}\n"
            f"{short(book['authors'], 100)} | {money(book['current_price'])} | {stock}")


def book_details(book):
    if not book:
        return "Book not found. Use /books or /search <title>."
    return (
        f"📚 {short(book['title'], 200)}\n"
        f"ID: {book['book_id']}\n"
        f"Authors: {short(book['authors'], 240)}\n"
        f"Publisher: {short(book['publisher'], 150)}\n"
        f"ISBN: {book['isbn']}\n"
        f"Publication year: {book['publication_year']}\n"
        f"Edition number: {book['edition_number']}\n"
        f"Pages: {book['page_count']}\n"
        f"Language: {short(book['language'], 40)}\n"
        f"Categories: {short(book['categories'], 240)}\n"
        f"Demo price: {money(book['current_price'])}\n"
        f"Demo stock: {book['available_quantity']}\n\n"
        f"{short(book['description'], 500)}"
    )


def page_response(rows, title, command, page, formatter):
    if not rows:
        return f"No results on page {page}. Use /{command} 1 to return to the first page."
    out = f"{title} — page {page}\n\n" + "\n\n".join(formatter(row) for row in rows[:PAGE_SIZE])
    if len(rows) > PAGE_SIZE and page < 1000:
        out += f"\n\nNext page: /{command} {page + 1}"
    if page > 1:
        out += f"\nPrevious page: /{command} {page - 1}"
    return out


def handle_command(text, catalog):
    """Pure command handler; database access is injected for easy testing."""
    parts = (text or "").strip().split(maxsplit=1)
    if not parts or not parts[0].startswith("/"):
        return "Send /help to browse the bookstore."
    command = parts[0].split("@", 1)[0][1:].lower()
    argument = parts[1].strip() if len(parts) == 2 else ""
    if command == "start":
        return "Welcome to Online Bookstore! 📚\nBrowse real books in our demonstration catalog.\n\n" + HELP
    if command == "help":
        return HELP
    if command == "book":
        try:
            book_id = integer(argument, 9223372036854775807)
        except ValueError:
            return "Usage: /book <positive book ID>\nExample: /book 1"
        return book_details(catalog.book(book_id))
    if command == "search":
        if not argument or len(argument) > 100:
            return "Usage: /search <title, author or ISBN> (1–100 characters)\nExample: /search Orwell"
        rows = catalog.search(argument)
        if not rows:
            return "No matching books."
        out = "Search results\n\n" + "\n\n".join(book_summary(b) for b in rows[:PAGE_SIZE])
        if len(rows) > PAGE_SIZE:
            out += "\n\nMore matches exist. Enter a more specific search."
        return out
    if command in ("books", "available", "authors", "publishers", "categories"):
        try:
            page = page_number(argument)
        except ValueError:
            return f"Usage: /{command} [page]\nPage must be a positive number (1–1000)."
        if command in ("books", "available"):
            return page_response(catalog.books(page, command == "available"),
                                 "Books in stock" if command == "available" else "Book catalog",
                                 command, page, book_summary)
        if command == "categories":
            def category_row(row):
                parent = f" (parent: {short(row['parent_name'])})" if row["parent_name"] else ""
                return f"{short(row['name'])}{parent} — {row['books']} books"
            return page_response(catalog.categories(page), "Categories", command, page, category_row)
        rows = catalog.authors(page) if command == "authors" else catalog.publishers(page)
        return page_response(rows, command.capitalize(), command, page,
                             lambda r: f"{short(r['name'])} — {r['books']} books")
    if command == "stats":
        s = catalog.stats()
        return (f"Catalog statistics\nTitles: {s['books']}\n"
                f"Titles in stock: {s['in_stock']}\nDemo copies available: {s['total_copies']}\n"
                f"Authors: {s['authors']}\nPublishers: {s['publishers']}\n"
                f"Categories: {s['categories']}")
    return "Unknown command. Send /help to see available commands."


def create_bot(token, catalog=None):
    """Use synchronous handlers so serverless requests finish before responding."""
    import telebot

    bot = telebot.TeleBot(token, threaded=False, parse_mode=None)
    catalog = catalog or Catalog()

    @bot.message_handler(content_types=["text"], func=lambda message: True)
    def respond(message):
        try:
            reply = handle_command(message.text, catalog)
        except Exception:
            # Never include SQL errors, environment variables or personal data in replies.
            reply = "The catalog is temporarily unavailable. Please try again later."
        bot.send_message(message.chat.id, reply[:4000], disable_web_page_preview=True)

    return bot
