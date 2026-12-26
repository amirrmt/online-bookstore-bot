-- Create a plain LOGIN role named bookstore_bot first (see README).
-- Run as database owner; the Vercel connection must use that role, never the owner.
BEGIN;
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM bookstore_bot;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM bookstore_bot;
GRANT USAGE ON SCHEMA public TO bookstore_bot;
GRANT SELECT ON publisher, author, category, book, book_author, book_category TO bookstore_bot;
ALTER ROLE bookstore_bot SET default_transaction_read_only TO on;
COMMIT;
