"""Reads and writes one Airtable base: a list that people also change by hand, or the data of a small app. Needs nothing but Python.

Settings: AIRTABLE_TOKEN (a personal access token for this one base) and AIRTABLE_BASE (starts with app).
Put it to use: into backend/. Without a token on() is False, and the app goes on without Airtable.

    for row in rows("Songs", "{Status} = 'New'"): print(row["id"], row["fields"]["Title"])
    add("Songs", [{"Title": "Song A"}])
    change("Songs", row["id"], {"Status": "Approved"})
    delete("Songs", [row["id"]])
    save("Songs", [{"Title": "Song A", "Status": "New"}], match=["Title"])   # adds it, or changes the row that is there
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.airtable.com/v0"
AT_ONCE = 10  # Airtable takes at most ten rows in one request
GAP = .21     # and at most five requests in a second


def on():
    return bool(os.getenv("AIRTABLE_TOKEN") and os.getenv("AIRTABLE_BASE"))


def rows(table, only=""):
    """All rows, 100 at a time. `only` is an Airtable formula. Empty fields are missing in `fields`."""
    found, more = [], {"filterByFormula": only} if only else {}
    while True:
        answer = _send("GET", table, query=more)
        found += answer["records"]
        if "offset" not in answer:
            return found
        more["offset"] = answer["offset"]


def add(table, new):
    """New rows. They come back with their ids."""
    return [row for part in _parts(new) for row in _send("POST", table, {"records": [{"fields": fields} for fields in part]})["records"]]


def change(table, id, fields):
    """These fields of one row. All others stay as they are, and None empties a field."""
    return _send("PATCH", table, {"records": [{"id": id, "fields": fields}]})["records"][0]


def delete(table, ids):
    for part in _parts(ids):
        _send("DELETE", table, query={"records[]": part})


def save(table, new, match):
    """Add rows, or change the row that has the same values in the `match` fields. So a second run makes no doubles."""
    return [row for part in _parts(new) for row in _send("PATCH", table, {
        "records": [{"fields": fields} for fields in part], "performUpsert": {"fieldsToMergeOn": match}})["records"]]


def _parts(everything):
    return [everything[start:start + AT_ONCE] for start in range(0, len(everything), AT_ONCE)]


def _send(method, table, body=None, query=None, tries=3):
    address = f"{API}/{os.environ['AIRTABLE_BASE']}/{urllib.parse.quote(table)}" + (f"?{urllib.parse.urlencode(query, doseq=True)}" if query else "")
    request = urllib.request.Request(address, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={"Authorization": "Bearer " + os.environ["AIRTABLE_TOKEN"], "Content-Type": "application/json"})
    time.sleep(GAP)
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as error:
        if error.code == 429 and tries > 1:
            time.sleep(30)  # Airtable asks for half a minute of rest
            return _send(method, table, body, query, tries - 1)
        why = {401: "The token is wrong.", 403: "The token may not open this base.", 404: "The base, the table or the row was not found.",
               422: "A field has another name or type than in Airtable, or the row is gone: " + error.read().decode()[:200]}
        raise RuntimeError("Airtable: " + why.get(error.code, f"answer {error.code}")) from None
