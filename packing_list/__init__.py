import os

from flask import Flask, render_template


def create_app():
    app = Flask(__name__)
    app.config["DATABASE"] = os.environ.get("PACKING_LIST_DB", "packing-list.db")

    @app.get("/")
    def index():
        return render_template("index.html")

    return app
