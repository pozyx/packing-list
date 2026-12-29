import os

from flask import Flask, redirect, render_template, request, url_for

from packing_list import storage

MAX_LENGTH = 100


def create_app():
    app = Flask(__name__)
    app.config["DATABASE"] = os.environ.get("PACKING_LIST_DB", "packing-list.db")
    app.teardown_appcontext(storage.close)

    def page(message=None, typed=""):
        items = storage.items()
        return render_template(
            "index.html",
            to_pack=[item for item in items if not item["packed"]],
            packed=[item for item in items if item["packed"]],
            message=message,
            typed=typed,
        )

    def back_to_list(**query):
        # A redirect, so that reloading the page doesn't repeat the change.
        return redirect(url_for("index", **query), code=303)

    @app.get("/")
    def index():
        return page()

    @app.post("/")
    def add():
        typed = request.form.get("name", "")
        name = " ".join(typed.split())
        if not name:
            return page("Write what you want to pack.", typed), 422
        if len(name) > MAX_LENGTH:
            return page(f"Use at most {MAX_LENGTH} characters.", typed), 422
        existing = storage.add(name)
        if existing is not None:
            return page(f"{existing} is already on the list.", typed), 422
        return back_to_list(added=1)

    @app.post("/items/<int:item_id>/packed")
    def set_packed(item_id):
        storage.set_packed(item_id, request.form.get("packed") == "1")
        return back_to_list()

    @app.post("/items/<int:item_id>/remove")
    def remove(item_id):
        storage.remove(item_id)
        return back_to_list()

    @app.post("/untick-all")
    def untick_all():
        storage.untick_all()
        return back_to_list()

    return app
