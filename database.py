"""Read-only PostgreSQL catalog queries. No private customer tables are queried."""
import os


PAGE_SIZE = 8
BOOK_COLUMNS = """
    b.book_id, b.title, b.isbn, b.publication_year, b.page_count,
    b.edition_number, b.language, b.description, b.current_price,
    b.available_quantity, p.name AS publisher,
    COALESCE((
        SELECT string_agg(a.first_name || ' ' || a.last_name, ', '
                          ORDER BY ba.display_order, a.author_id)
        FROM book_author ba JOIN author a USING (author_id)
        WHERE ba.book_id = b.book_id
    ), '') AS authors,
    COALESCE((
        SELECT string_agg(c.name, ', ' ORDER BY c.name)
        FROM book_category bc JOIN category c USING (category_id)
        WHERE bc.book_id = b.book_id
    ), '') AS categories
"""
BOOK_FROM = " FROM book b JOIN publisher p ON p.publisher_id = b.publisher_id "


def query(sql, params=()):
    """Run a parameterized SELECT in its own short, read-only transaction."""
    import psycopg2
    from psycopg2.extras import RealDictCursor

    conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=8)
    try:
        conn.set_session(readonly=True)
        with conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SET LOCAL statement_timeout = '5000ms'")
                cur.execute(sql, params)
                return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def literal_pattern(value):
    """Escape LIKE syntax so user input is interpreted as literal text."""
    return "%" + value.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"


class Catalog:
    def __init__(self, executor=query):
        self.run = executor

    def books(self, page=1, available_only=False):
        clause = " AND b.available_quantity > 0" if available_only else ""
        return self.run(
            "SELECT " + BOOK_COLUMNS + BOOK_FROM
            + " WHERE b.status = 'active'" + clause
            + " ORDER BY b.book_id LIMIT %s OFFSET %s",
            (PAGE_SIZE + 1, (page - 1) * PAGE_SIZE),
        )

    def book(self, book_id):
        rows = self.run(
            "SELECT " + BOOK_COLUMNS + BOOK_FROM
            + " WHERE b.status = 'active' AND b.book_id = %s",
            (book_id,),
        )
        return rows[0] if rows else None

    def search(self, term):
        pattern = literal_pattern(term)
        return self.run(
            "SELECT " + BOOK_COLUMNS + BOOK_FROM + """
            WHERE b.status = 'active'
            AND (b.title ILIKE %s ESCAPE '!' OR b.isbn ILIKE %s ESCAPE '!'
                 OR EXISTS (
                    SELECT 1 FROM book_author ba JOIN author a USING (author_id)
                    WHERE ba.book_id = b.book_id
                      AND (a.first_name || ' ' || a.last_name) ILIKE %s ESCAPE '!'
                 ))
            ORDER BY b.title, b.book_id LIMIT %s
            """,
            (pattern, pattern, pattern, PAGE_SIZE + 1),
        )

    def authors(self, page=1):
        return self.run("""
            SELECT a.author_id, a.first_name || ' ' || a.last_name AS name,
                   COUNT(DISTINCT b.book_id) AS books
            FROM author a
            JOIN book_author ba USING (author_id)
            JOIN book b ON b.book_id = ba.book_id AND b.status = 'active'
            GROUP BY a.author_id, a.first_name, a.last_name
            ORDER BY name, a.author_id LIMIT %s OFFSET %s
        """, (PAGE_SIZE + 1, (page - 1) * PAGE_SIZE))

    def publishers(self, page=1):
        return self.run("""
            SELECT p.publisher_id, p.name, COUNT(b.book_id) AS books
            FROM publisher p JOIN book b ON b.publisher_id = p.publisher_id
                AND b.status = 'active'
            GROUP BY p.publisher_id, p.name
            ORDER BY p.name, p.publisher_id LIMIT %s OFFSET %s
        """, (PAGE_SIZE + 1, (page - 1) * PAGE_SIZE))

    def categories(self, page=1):
        return self.run("""
            SELECT c.category_id, c.name, parent.name AS parent_name,
                   COUNT(b.book_id) AS books
            FROM category c LEFT JOIN category parent ON parent.category_id = c.parent_category_id
            LEFT JOIN book_category bc ON bc.category_id = c.category_id
            LEFT JOIN book b ON b.book_id = bc.book_id AND b.status = 'active'
            GROUP BY c.category_id, c.name, parent.name
            ORDER BY c.category_id LIMIT %s OFFSET %s
        """, (PAGE_SIZE + 1, (page - 1) * PAGE_SIZE))

    def stats(self):
        return self.run("""
            SELECT COUNT(*) AS books,
                COUNT(*) FILTER (WHERE available_quantity > 0) AS in_stock,
                COALESCE(SUM(available_quantity), 0) AS total_copies,
                COUNT(DISTINCT publisher_id) AS publishers,
                (SELECT COUNT(DISTINCT ba.author_id)
                 FROM book_author ba JOIN book x USING (book_id)
                 WHERE x.status = 'active') AS authors,
                (SELECT COUNT(DISTINCT bc.category_id)
                 FROM book_category bc JOIN book x USING (book_id)
                 WHERE x.status = 'active') AS categories
            FROM book WHERE status = 'active'
        """)[0]
