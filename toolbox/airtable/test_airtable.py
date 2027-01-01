"""The door to Airtable, and a played Airtable for the checks of the whole app. Goes into tests/ together with airtable.py.

No check opens the real base. The played one follows the documentation of Airtable and lives for one check:

    base = play(self, Songs=["Title", "Status"])    # an empty table with these fields
"""
import itertools
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch
from urllib.parse import parse_qs, unquote, urlsplit

from backend import airtable


def play(check, **tables):
    """From here on airtable.py talks to this base. base.rows[table] is {id: fields}, base.asked holds every request.
    It gives every row and only notes the formulas, because it cannot calculate them."""
    base = HTTPServer(("127.0.0.1", 0), Played)
    base.fields, base.rows, base.asked, base.formulas, base.busy, base.ids = tables, {name: {} for name in tables}, [], [], 0, itertools.count(1)
    threading.Thread(target=base.serve_forever, args=(.01,), daemon=True).start()
    check.addCleanup(base.server_close)
    check.addCleanup(base.shutdown)
    base.waits = []
    for change in (patch.object(airtable, "API", f"http://127.0.0.1:{base.server_port}"), patch.object(airtable.time, "sleep", base.waits.append),
                   patch.dict("os.environ", AIRTABLE_TOKEN="played", AIRTABLE_BASE="appPlayed")):
        change.start()
        check.addCleanup(change.stop)
    return base


class Played(BaseHTTPRequestHandler):
    def do(self):
        base, url = self.server, urlsplit(self.path)
        table, query = unquote(url.path.split("/")[-1]), parse_qs(url.query)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"] or 0)) or "{}")
        sent, ids, rows = body.get("records", []), query.get("records[]", []), base.rows.get(table)
        base.asked.append((self.command, len(sent) or len(ids)))
        if base.busy:
            base.busy -= 1
            return self.answer(429)
        if self.headers["Authorization"] != "Bearer played" or rows is None:
            return self.answer(401 if rows is not None else 404)
        wrong = {name for row in sent for name in row["fields"]} - set(base.fields[table])
        gone = {*ids, *(row["id"] for row in sent if "id" in row)} - set(rows)
        if wrong or gone or base.asked[-1][1] > 10:
            return self.answer(422, error=f"Unknown field {wrong}, or no such row {gone}, or more than ten rows")
        if self.command == "GET":
            base.formulas += query.get("filterByFormula", [])
            start = int(query.get("offset", ["0"])[0])
            return self.answer(200, records=self.show(rows, list(rows)[start:start + 100]), **({"offset": str(start + 100)} if len(rows) > start + 100 else {}))
        if self.command == "DELETE":
            return self.answer(200, records=[{"id": id, "deleted": rows.pop(id) is not None} for id in ids])
        match, done = body.get("performUpsert", {}).get("fieldsToMergeOn", []), []
        for row in sent:
            same = [id for id, old in rows.items() if match and all(old.get(name) == row["fields"].get(name) for name in match)]
            done.append(row.get("id") or (same or [f"rec{next(base.ids)}"])[0])
            rows[done[-1]] = {**rows.get(done[-1], {}), **row["fields"]}
        self.answer(200, records=self.show(rows, done))

    do_GET = do_POST = do_PATCH = do_DELETE = do

    def show(self, rows, ids):
        return [{"id": id, "fields": {name: value for name, value in rows[id].items() if value not in (None, "")}} for id in ids]  # empty fields are missing

    def answer(self, code, **body):
        text = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(text)))
        self.end_headers()
        self.wfile.write(text)

    def log_message(self, *_):
        pass


class Airtable(unittest.TestCase):
    def setUp(self):
        self.base = play(self, **{"My songs": ["Title", "Status"]})

    def add(self, count):
        return airtable.add("My songs", [{"Title": f"Song {k}", "Status": "New"} for k in range(count)])

    def test_many_rows_go_in_tens_and_come_back_in_hundreds(self):
        self.assertEqual(len(self.add(25)), 25)
        self.assertEqual(self.base.asked, [("POST", 10), ("POST", 10), ("POST", 5)])
        self.assertGreaterEqual(min(self.base.waits), .2)  # never more than five requests in a second
        self.add(180)
        self.base.asked.clear()
        self.assertEqual([row["fields"]["Title"] for row in airtable.rows("My songs", "{Status} = 'New'")][24:26], ["Song 24", "Song 0"])
        self.assertEqual((len(self.base.asked), self.base.formulas), (3, ["{Status} = 'New'"] * 3))

    def test_a_change_leaves_all_other_fields_as_they_are(self):
        first, second = self.add(2)
        self.assertEqual(airtable.change("My songs", first["id"], {"Status": "Approved"})["fields"], {"Title": "Song 0", "Status": "Approved"})
        airtable.change("My songs", first["id"], {"Status": None})
        self.assertEqual([row["fields"] for row in airtable.rows("My songs")], [{"Title": "Song 0"}, second["fields"]])

    def test_delete_takes_only_these_rows(self):
        ids = [row["id"] for row in self.add(13)]
        airtable.delete("My songs", ids[:12])
        self.assertEqual([row["id"] for row in airtable.rows("My songs")], ids[12:])

    def test_a_second_run_makes_no_doubles(self):
        for status in ("New", "Approved"):
            airtable.save("My songs", [{"Title": "Song A", "Status": status}, {"Title": "Song B"}], match=["Title"])
        self.assertEqual([row["fields"] for row in airtable.rows("My songs")], [{"Title": "Song A", "Status": "Approved"}, {"Title": "Song B"}])

    def test_it_rests_when_airtable_is_busy_and_gives_up_after_the_third_time(self):
        self.base.busy = 2
        self.assertEqual(len(self.add(1)), 1)
        self.assertEqual(self.base.waits.count(30), 2)
        self.base.busy = 3
        with self.assertRaisesRegex(RuntimeError, "429"):
            self.add(1)

    def test_every_problem_says_what_to_look_at_and_never_shows_the_token(self):
        row = self.add(1)[0]
        airtable.delete("My songs", [row["id"]])
        for call, words in ((lambda: airtable.change("My songs", row["id"], {"Status": "New"}), "row is gone"),
                            (lambda: airtable.add("My songs", [{"Titel": "typo"}]), "Titel"), (lambda: airtable.rows("Typo"), "not found")):
            with self.subTest(words), self.assertRaisesRegex(RuntimeError, words):
                call()
        with patch.dict("os.environ", AIRTABLE_TOKEN="old-token"), self.assertRaises(RuntimeError) as problem:
            self.add(1)
        self.assertIn("token is wrong", str(problem.exception))
        self.assertNotIn("old-token", str(problem.exception))

    def test_without_a_token_the_app_can_go_on(self):
        self.assertTrue(airtable.on())
        with patch.dict("os.environ", AIRTABLE_TOKEN=""):
            self.assertFalse(airtable.on())


if __name__ == "__main__":
    unittest.main()
