import os
import unittest

from database import Catalog


@unittest.skipUnless(os.environ.get("TEST_DATABASE_URL"), "No disposable TEST_DATABASE_URL")
class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
        cls.catalog = Catalog()

    def test_catalog(self):
        self.assertEqual(len(self.catalog.books()), 9)  # includes the next-page signal
        self.assertEqual(self.catalog.book(1)["title"], "Atomic Habits")
        self.assertIsNone(self.catalog.book(999))
        self.assertEqual({r["title"] for r in self.catalog.search("Orwell")}, {"1984", "Animal Farm"})
        self.assertEqual(self.catalog.search("x' OR 1=1 --"), [])
        self.assertEqual(self.catalog.search("%"), [])
        self.assertTrue(all(b["available_quantity"] > 0 for b in self.catalog.books(1, True)))

    def test_aggregates(self):
        stats = self.catalog.stats()
        self.assertEqual(stats["books"], 12)
        self.assertEqual(stats["in_stock"], 11)
        self.assertEqual(stats["authors"], 12)
        self.assertEqual(stats["publishers"], 8)
        self.assertEqual(stats["categories"], 12)
        self.assertEqual(len(self.catalog.authors()), 9)
        self.assertEqual(len(self.catalog.publishers()), 8)
        self.assertEqual(len(self.catalog.categories()), 9)

    def test_restricted_role(self):
        from database import query
        result = query("""SELECT has_table_privilege(current_user,'book','SELECT') AS catalog,
          has_table_privilege(current_user,'book','INSERT') AS write,
          has_table_privilege(current_user,'customer','SELECT') AS private""")[0]
        self.assertTrue(result["catalog"])
        self.assertFalse(result["write"])
        self.assertFalse(result["private"])


if __name__ == "__main__":
    unittest.main()
