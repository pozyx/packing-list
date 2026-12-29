# Plan: Write down what to pack for a trip and tick off what's in the bag (#3)

Status: approved by Martin on 2026-12-29 (in chat)
Spec: [spec.md](spec.md). Made in plan mode.

## Context

The app can't make or keep a list yet; this builds the first one. Today `packing_list/__init__.py` has `create_app()`
with one route, `/`, which shows `packing_list/templates/index.html` (only the heading). The setting `DATABASE` (from
`PACKING_LIST_DB`, default `packing-list.db`) exists but nothing uses it. `tests/test_app.py` has one test, for the
heading; it calls `create_app()` with the default database path.

## Design choices

- **Storage: SQLite, through Python's own `sqlite3`.** No new dependency, safe when two tabs write at once, and it fits
  the existing `DATABASE` setting. Turned down: a JSON file (two writes at once can lose one), an ORM (a dependency for
  one table).
- **One table, `item`:** `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `name`, `name_key` (`UNIQUE`), `packed` (0 or 1).
  The order is by `id`. `AUTOINCREMENT` means an id is never used again, so an old tab can't act on a newer thing.
- **The table is made when the database is opened** (`CREATE TABLE IF NOT EXISTS`). No migration tool: there's no
  earlier data. Turned down: a separate set-up command, one more thing to forget.
- **Duplicates: `name_key`** is the cleaned name in Unicode NFC form, then `casefold()`. So "Č" equals "č", an accent
  still makes a different thing, and the two ways to store "č" are the same. SQLite's own `NOCASE` only knows A to Z.
- **Plain HTML forms, and a redirect to `/` after every successful change.** That makes a reload harmless. Turned down:
  a JSON API with JavaScript, more code for the same page.
- **A tick sends the wanted state** (`packed=1` or `packed=0`), not "switch it", so a tick from an old tab can't untick.
- **A little inline JavaScript**, only to send the form when a box is ticked and to ask "Untick everything?". So the app
  needs JavaScript for these two.
- **Adding posts to `/` itself.** A refused input shows the page again at the same address, with status 422, the message
  and the typed text.

## Steps

1. **Tests first** (`sdlc:test-writer`), all through the pages with Flask's test client, by the page contract below.
   `tests/conftest.py` gets a fixture, used by every test automatically, that points `PACKING_LIST_DB` to a file in
   pytest's temporary folder, so no test touches real data. Run them, see them red, and commit them on their own.
2. **Storage**, new `packing_list/storage.py`: open the database (one connection per request, closed at its end) and
   make the table; list the things in order; add one (returns the existing name when it's a duplicate, checked by the
   `UNIQUE` key in the same transaction); set `packed` for one; remove one; untick all. Changing a thing that's gone
   does nothing.
3. **Routes**, in `create_app()`:
   - `GET /`: the page.
   - `POST /` with `name`: clean the spaces, check blank, then length (100), then duplicate. Refused: the page with
     status 422. Added: redirect to `/?added=1`, which only puts the cursor back in the text box.
   - `POST /items/<id>/packed` with `packed` = `1` or `0`; `POST /items/<id>/remove`; `POST /untick-all`. Each redirects
     to `/`, also when the thing is gone.
4. **The page**, `packing_list/templates/index.html`, by the page contract, with a few lines of CSS in the page itself.
   Jinja's automatic escaping shows special characters as typed. The tick boxes have `autocomplete="off"`, so a browser
   can't bring back an old tick on a reload. Long words wrap.
5. **Docs:** the sections under "Files touched".

**Page contract**, for the tests and the page:
- `<h1>Packing list</h1>`, as today.
- The add form posts to `/`; its text box is `name="name"`. The message has `role="alert"`.
- The parts are `<section id="to-pack">` and `<section id="packed">`, each with an `<h2>` such as "Still to pack (2)".
- Each thing is an `<li>` with its name in a `<label>`, a checkbox (`checked` when packed) in a form to
  `/items/<id>/packed`, and a "Remove" button in a form to `/items/<id>/remove`.
- "Untick everything" is a button in a form to `/untick-all`.

## Files touched

- `tests/conftest.py` (new), `tests/test_packing_list.py` (new). `tests/test_app.py` stays as it is.
- `packing_list/storage.py` (new), `packing_list/__init__.py`, `packing_list/templates/index.html`.
- `CLAUDE.md`, "Architecture": "Nothing is stored yet" becomes a line on `packing_list/storage.py`.
- `docs/features.md`: the introduction and "Home page" are updated; new section "The list" with the rules.
- `docs/user-guide.md`: "Open the app" is updated; new sections on writing the list, packing, and the next trip.

## Test plan

"Page" is a pytest test through Flask's test client, in `tests/test_packing_list.py`. "Browser" is a step in `verify.md`.

| AC | Test (where) |
|---|---|
| AC1 | Empty list: heading, message, no parts, no button (page) |
| AC2 | Add two: order, unticked, counts, empty box (page); Enter adds too (browser) |
| AC3 | Tick one of three: it moves to "Packed" (page); by a click on the box (browser) |
| AC4 | Untick: back to its place in the order (page) |
| AC5 | Tick all, last one first: message and order (page) |
| AC6 | Remove an unticked thing, then a ticked one: empty list (page) |
| AC7 | Untick everything: all back in order, button gone (page); the question and a yes (browser) |
| AC8 | The question and a cancel: still ticked (browser only: the question is JavaScript) |
| AC9 | A second `create_app()` on the same database shows the same list (page); stop and start the app (browser) |
| AC10 | Only spaces: message, nothing added (page) |
| AC11 | 101 letters refused with the text still in the box, 100 accepted (page) |
| AC12 | " socks " refused when Socks is unticked, and when it's ticked (page) |
| AC13 | "čepice" refused after "Čepice", "Cepice" added (page) |
| AC14 | "  Rain   jacket " saved as "Rain jacket", then "rain jacket" refused (page) |
| AC15 | HTML and special characters are escaped (page); they look as typed (browser) |
| AC16 | Adding answers with a redirect, and loading `/` again shows Socks once with no message (page); a real reload (browser) |
| AC17 | Tick twice; then tick and remove a removed thing: current list, no error (page); two tabs (browser) |
| AC18 | Remove and add again: at the end, unticked (page) |
| — | Reload after ticking and removing: both answer with a redirect (page) |
| — | Length counted after cleaning: 100 letters with spaces around them are accepted (page) |
| — | An emoji is shown as typed (page) |
| — | An old tab can't act on a new thing: remove the last thing, add another, tick the old id: the new one stays unticked (page) |
| — | First start with no database file: the page opens (page, in AC1) |

## Risks

- **The page may jump to the top after a tick**, because it loads again. Tried in the browser with 30 things; if it
  jumps, I tell you at the verify gate and you decide whether to fix it now.
- **Another website open in the same browser could send a change to the app**, since there's no login or token. The worst
  it can do is change the packing list, so it's accepted here. It has to be solved before the app is opened to a network.
- **The default database path is relative**, so starting the app from another folder shows an empty list. That's how the
  setting works today; the user guide says to start it from the same folder.

## Verification

Automated: `.venv/bin/python -m ruff check .` and `.venv/bin/python -m pytest -q`.

In the browser, on throwaway data (`PACKING_LIST_DB` set to a temporary file):
- Add with the button and with Enter; the cursor is back in the box after each.
- Tick and untick by clicking; "Untick everything" with a cancel, then with a yes.
- Reload after an add; stop and start the app: the list is the same.
- Two tabs, as in AC17.
- `<b>Hat</b>` and a 100-letter word look right in a narrow window; 30 things: see whether the page jumps.
