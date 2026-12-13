
from flask import Flask
from dotenv import load_dotenv
import os

def create_app():
    load_dotenv()

    app = Flask(__name__)

    @app.route("/")
    def home():
        return "Welcome to NEXORA - E-commerce Analytics Platform!"

    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "nexora-development-key"
    )

    return app
