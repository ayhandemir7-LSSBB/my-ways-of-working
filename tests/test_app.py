"""The starter app. The first real card replaces these tests together with the app."""
import json
import unittest
from urllib.request import urlopen

import app


class StarterApp(unittest.TestCase):
    def test_search_looks_at_both_columns_and_ignores_case(self):
        self.assertEqual(app.rows("SPANISH"), [["Learn ten Spanish words a day", "Travellers"]])
        self.assertEqual(app.rows(" families "), [["Plan the meals of a week", "Families"]])
        self.assertEqual(app.rows("nothing like this"), [])

    def test_only_this_computer_can_open_it_until_it_is_online(self):
        self.assertEqual(app.address({}), ("127.0.0.1", None))
        self.assertEqual(app.address({"PORT": "10000"}), ("0.0.0.0", 10000))

    def test_the_page_opens_with_the_demo_data(self):
        _, url, _ = app.page.launch(prevent_thread_lock=True, quiet=True, server_name="127.0.0.1")
        self.addCleanup(app.page.close)
        with urlopen(url + "config") as answer:
            config = json.dumps(json.load(answer))
        self.assertIn("It works", config)
        self.assertIn("Busy parents", config)


if __name__ == "__main__":
    unittest.main()
