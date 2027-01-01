"""The starter app. The first real card replaces these tests together with the app."""
import unittest
from unittest.mock import patch
from urllib.request import urlopen

import app
from backend import actions


def ask(action, **data):
    return actions.command({"action": action, **data})


class StarterApp(unittest.TestCase):
    def setUp(self):
        kept = [dict(idea) for idea in actions.IDEAS]
        self.addCleanup(lambda: actions.IDEAS.__setitem__(slice(None), kept))

    def test_search_looks_at_both_texts_and_ignores_case(self):
        self.assertEqual([idea["name"] for idea in ask("ideas", word="SPANISH")["ideas"]], ["Learn ten Spanish words a day"])
        self.assertEqual([idea["name"] for idea in ask("ideas", word=" Families ")["ideas"]], ["Plan the meals of a week"])
        self.assertEqual(ask("ideas", word="nothing like this"), {"ideas": []})

    def test_add_and_remove(self):
        ask("add", name=" Cook with what is left ", audience="")
        first = ask("ideas")["ideas"][0]
        self.assertEqual((first["name"], first["audience"]), ("Cook with what is left", "everyone"))
        ask("remove", id=first["id"])
        self.assertNotIn(first, ask("ideas")["ideas"])

    def test_a_problem_is_explained_and_an_error_shows_no_details(self):
        self.assertIn("Please write down the idea", ask("add", name="  ")["error"])
        with patch.dict(actions.ACTIONS, ideas=lambda: 1 / 0), patch("builtins.print") as log:
            self.assertEqual(ask("ideas"), {"error": "That did not work. Please try again."})
        self.assertEqual(log.call_args.args, ("ZeroDivisionError in command()",))

    def test_only_this_computer_can_open_it_until_it_is_online(self):
        self.assertEqual(app.address({}), ("127.0.0.1", None))
        self.assertEqual(app.address({"PORT": "10000"}), ("0.0.0.0", 10000))

    def test_the_page_opens(self):
        page, (_, url, _) = app.start(prevent_thread_lock=True, quiet=True)
        self.addCleanup(page.close)
        with urlopen(url) as answer:
            self.assertIn("--accent", answer.read().decode())  # our styles are in the page


if __name__ == "__main__":
    unittest.main()
