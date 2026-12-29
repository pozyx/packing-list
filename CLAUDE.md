# Packing list

A small web app for packing lists for trips. Python and Flask. Keep it simple, with few dependencies.

## Commands

- Set up, once per checkout or worktree: `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`
- Build (a lint check, since nothing is compiled): `.venv/bin/python -m ruff check .`
- Test: `.venv/bin/python -m pytest -q`
- One test: `.venv/bin/python -m pytest -q tests/test_app.py::test_home_page_shows_the_title`
- Run the app: `.venv/bin/python -m flask --app packing_list run`, then open http://127.0.0.1:5000

## Architecture

One Flask app, made by `create_app()` in `packing_list/__init__.py`, which holds the routes. The pages are Jinja
templates. The list is stored in a SQLite database, through `packing_list/storage.py`. The setting `DATABASE` is its path
(from the environment variable `PACKING_LIST_DB`, default `packing-list.db`): use it for anything stored, so a test copy
never touches real data.

- `packing_list/`: the app
- `packing_list/templates/`: the HTML pages
- `tests/`: the pytest tests
- `docs/`: product docs, work items and the process log

## Releases

Nobody uses the app yet. A merge only changes `main`; whoever runs the app does so from their own checkout.
