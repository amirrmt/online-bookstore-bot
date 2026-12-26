import unittest
from unittest.mock import Mock

from bot import COMMANDS, handle_command
from database import Catalog, literal_pattern

BOOK = {
    "book_id": 1, "title": "Atomic Habits", "authors": "James Clear",
    "publisher": "Avery", "isbn": "9780735211292", "publication_year": 2018,
    "edition_number": 1, "page_count": 320, "language": "English",
    "categories": "Personal development", "current_price": 8500000,
    "available_quantity": 18, "description": "Small improvements.",
}


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.repo = Mock()
        self.repo.books.return_value = [BOOK]
        self.repo.book.return_value = BOOK
        self.repo.search.return_value = [BOOK]
        self.repo.authors.return_value = [{"name": "James Clear", "books": 1}]
        self.repo.publishers.return_value = [{"name": "Avery", "books": 2}]
        self.repo.categories.return_value = [{"name": "Personal development", "parent_name": "Nonfiction", "books": 3}]
        self.repo.stats.return_value = {"books": 12, "in_stock": 11, "total_copies": 114, "authors": 12, "publishers": 8, "categories": 12}

    def call(self, cmd):
        return handle_command(cmd, self.repo)

    def test_start_and_help(self):
        self.assertIn("Welcome", self.call("/start"))
        for command, _ in COMMANDS:
            if command != "start":
                self.assertIn("/" + command, self.call("/help"))
        self.repo.assert_not_called()

    def test_book_details(self):
        response = self.call("/book 1")
        for expected in ["Atomic Habits", "James Clear", "9780735211292", "8,500,000 IRR"]:
            self.assertIn(expected, response)
        self.repo.book.assert_called_once_with(1)

    def test_nonexistent_book(self):
        self.repo.book.return_value = None
        self.assertIn("not found", self.call("/book 999"))

    def test_invalid_ids(self):
        for raw in ["/book", "/book -1", "/book abc", "/book 9223372036854775808", "/book 0", "/book 1 2"]:
            self.assertIn("Usage", self.call(raw))
        self.repo.book.assert_not_called()

    def test_books_pagination(self):
        self.repo.books.return_value = [BOOK] * 9
        reply = self.call("/books 2")
        self.assertIn("/books 3", reply)
        self.assertIn("/books 1", reply)
        self.assertEqual(reply.count("Atomic Habits"), 8)
        self.repo.books.assert_called_once_with(2, False)

    def test_available(self):
        self.assertIn("in stock", self.call("/available"))
        self.repo.books.assert_called_once_with(1, True)

    def test_empty_page(self):
        self.repo.books.return_value = []
        self.assertIn("No results", self.call("/books 99"))

    def test_invalid_pages(self):
        self.assertIn("Usage", self.call("/books 0"))
        self.assertIn("Usage", self.call("/authors 1001"))
        self.assertIn("Usage", self.call("/categories abc"))

    def test_search_does_not_modify_input(self):
        self.assertIn("Atomic Habits", self.call("/search x' OR 1=1 --"))
        self.repo.search.assert_called_once_with("x' OR 1=1 --")
        self.assertIn("Usage", self.call("/search"))

    def test_search_no_match(self):
        self.repo.search.return_value = []
        self.assertIn("No matching", self.call("/search unknown"))

    def test_reference_lists(self):
        self.assertIn("James Clear", self.call("/authors"))
        self.assertIn("Avery", self.call("/publishers"))
        self.assertIn("parent: Nonfiction", self.call("/categories"))

    def test_statistics(self):
        self.assertIn("Titles: 12", self.call("/stats"))

    def test_unknown_and_plain_text(self):
        self.assertIn("Unknown", self.call("/orders"))
        self.assertIn("/help", self.call("hello"))
        self.assertIn("Atomic Habits", self.call("/book@OnlineBookstoreBot 1"))

    def test_literal_search_pattern(self):
        self.assertEqual(literal_pattern("a%!_b"), "%a!%!!!_b%")

    def test_query_binding(self):
        runner = Mock(return_value=[])
        repo = Catalog(runner)
        malicious = "x' OR 1=1 --"
        repo.search(malicious)
        sql, params = runner.call_args.args
        self.assertNotIn(malicious, sql)
        self.assertIn(malicious, params[0])
        self.assertEqual(sql.count("%s"), len(params))
        repo.book(99)
        sql, params = runner.call_args.args
        self.assertEqual(params, (99,))
        self.assertIn("b.book_id = %s", sql)


if __name__ == "__main__":
    unittest.main()
