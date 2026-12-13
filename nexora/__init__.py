
from flask import Flask, render_template
from dotenv import load_dotenv
import os

def create_app():
    load_dotenv()

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
        static_url_path="/static"
)

    @app.route("/")
    def home():
        return render_template("index.html")

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "nexora-development-key"
    )

    return app
